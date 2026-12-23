"""Independent validation and descriptive statistics for the synthetic DUM workbook.

Preserves the internship checks and Excel report; the CLI now returns a failure
exit status when the original aggregate anomaly count is nonzero.
"""
import argparse
from pathlib import Path
import pandas as pd


def distribution_pct(serie):
    """Summarize observed frequencies as counts and percentages."""
    resultat = serie.value_counts(dropna=False).to_frame("effectif")
    resultat["pourcentage"] = (resultat["effectif"] / len(serie) * 100).round(2)
    return resultat


def validate(workbook: Path, output_dir: Path) -> int:
    """Run the original independent checks and export the validation workbook."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    # 1. Lecture
    declarations = pd.read_excel(workbook, sheet_name="DECLARATION_DUM")
    articles = pd.read_excel(workbook, sheet_name="ARTICLE_DUM")

    print("=== VALIDATION DU DATASET DUM SYNTHETIQUE ===")
    print()

    # 2. Contrôles structurels
    print("1) CONTROLES STRUCTURELS")
    print(f"- Nombre de declarations : {len(declarations)}")
    print(f"- Nombre d'articles      : {len(articles)}")
    print(f"- Doublons id_declaration : {declarations['id_declaration'].duplicated().sum()}")
    print(f"- Doublons id_article     : {articles['id_article'].duplicated().sum()}")
    print(f"- Valeurs manquantes DECLARATION_DUM : {declarations.isna().sum().sum()}")
    print(f"- Valeurs manquantes ARTICLE_DUM     : {articles.isna().sum().sum()}")
    print()

    # 3. Domaines
    regimes_valides = {"REG01", "REG02", "REG03", "REG04"}
    pays_valides = {"CN", "ES", "FR", "TR", "DE", "IT", "US", "AE"}
    modes_valides = {"MAR", "ROU", "AIR"}
    marchandises_valides = {"M01", "M02", "M03", "M04", "M05"}

    erreurs_regime = (~declarations["code_regime_douanier"].isin(regimes_valides)).sum()
    erreurs_pays = (~declarations["pays_provenance"].isin(pays_valides)).sum()
    erreurs_mode = (~declarations["code_mode_transport"].isin(modes_valides)).sum()
    erreurs_marchandise = (~articles["code_marchandise"].isin(marchandises_valides)).sum()
    erreurs_origine = (~articles["pays_origine_article"].isin(pays_valides)).sum()

    print("2) VALIDATION DES DOMAINES")
    print(f"- Regimes invalides         : {erreurs_regime}")
    print(f"- Pays provenance invalides : {erreurs_pays}")
    print(f"- Modes transport invalides : {erreurs_mode}")
    print(f"- Marchandises invalides    : {erreurs_marchandise}")
    print(f"- Pays origine invalides    : {erreurs_origine}")
    print()

    # 4. Numériques
    poids_invalides = (articles["poids_net_article_kg"] <= 0).sum()
    valeurs_invalides = (articles["valeur_article_mad"] <= 0).sum()
    totaux_invalides = (declarations["valeur_totale_declaree_mad"] <= 0).sum()

    print("3) VALIDATION NUMERIQUE")
    print(f"- Poids <= 0           : {poids_invalides}")
    print(f"- Valeurs article <= 0 : {valeurs_invalides}")
    print(f"- Valeurs totales <= 0 : {totaux_invalides}")
    print()

    # 5. Relations
    ids_declarations = set(declarations["id_declaration"])
    ids_articles = set(articles["id_declaration"])
    articles_sans_declaration = len(ids_articles - ids_declarations)

    nb_articles_par_dum = articles.groupby("id_declaration").size()
    declarations_sans_article = (~declarations["id_declaration"].isin(nb_articles_par_dum.index)).sum()

    print("4) VALIDATION DES RELATIONS")
    print(f"- References article -> declaration inexistantes : {articles_sans_declaration}")
    print(f"- Declarations sans article                       : {declarations_sans_article}")
    print(f"- Min articles par DUM : {nb_articles_par_dum.min()}")
    print(f"- Max articles par DUM : {nb_articles_par_dum.max()}")
    print()

    # 6. Agrégat
    sommes_articles = articles.groupby("id_declaration")["valeur_article_mad"].sum().round(2)
    controle_total = declarations[["id_declaration", "valeur_totale_declaree_mad"]].copy()
    controle_total["somme_articles"] = controle_total["id_declaration"].map(sommes_articles)
    controle_total["ecart"] = (
        controle_total["valeur_totale_declaree_mad"] - controle_total["somme_articles"]
    ).abs().round(2)

    erreurs_total = (controle_total["ecart"] > 0.01).sum()

    print("5) VALIDATION DE L'AGREGAT")
    print(f"- DUM avec total incoherent : {erreurs_total}")
    print(f"- Ecart maximal observe      : {controle_total['ecart'].max():.2f} MAD")
    print()

    # 7. Distributions
    dist_regimes = distribution_pct(declarations["code_regime_douanier"])
    dist_provenance = distribution_pct(declarations["pays_provenance"])
    dist_transport = distribution_pct(declarations["code_mode_transport"])
    dist_marchandises = distribution_pct(articles["code_marchandise"])
    dist_origines = distribution_pct(articles["pays_origine_article"])
    dist_nb_articles = distribution_pct(nb_articles_par_dum)

    print("6) DISTRIBUTIONS OBSERVEES")
    print("\nRegimes :")
    print(dist_regimes)
    print("\nPays de provenance :")
    print(dist_provenance)
    print("\nModes de transport :")
    print(dist_transport)
    print("\nMarchandises :")
    print(dist_marchandises)
    print()

    # 8. Dépendances
    table_provenance_transport = pd.crosstab(
        declarations["pays_provenance"],
        declarations["code_mode_transport"],
        normalize="index"
    ).mul(100).round(2)

    table_transport_bureau = pd.crosstab(
        declarations["code_mode_transport"],
        declarations["code_bureau_douane"],
        normalize="index"
    ).mul(100).round(2)

    table_marchandise_origine = pd.crosstab(
        articles["code_marchandise"],
        articles["pays_origine_article"],
        normalize="index"
    ).mul(100).round(2)

    correlation_poids_valeur = articles[
        ["poids_net_article_kg", "valeur_article_mad"]
    ].corr().iloc[0, 1]

    print("7) DEPENDANCES")
    print(f"- Correlation poids / valeur : {correlation_poids_valeur:.3f}")
    print("\nProvenance x transport (% par provenance) :")
    print(table_provenance_transport)
    print()

    # 9. Statistiques numériques
    stats_numeriques = articles[
        ["poids_net_article_kg", "valeur_article_mad"]
    ].describe().round(2)

    print("8) STATISTIQUES NUMERIQUES")
    print(stats_numeriques)
    print()

    # 10. Bilan
    nb_erreurs = int(
        declarations["id_declaration"].duplicated().sum()
        + articles["id_article"].duplicated().sum()
        + declarations.isna().sum().sum()
        + articles.isna().sum().sum()
        + erreurs_regime
        + erreurs_pays
        + erreurs_mode
        + erreurs_marchandise
        + erreurs_origine
        + poids_invalides
        + valeurs_invalides
        + totaux_invalides
        + articles_sans_declaration
        + declarations_sans_article
        + erreurs_total
    )

    print("=== BILAN GLOBAL ===")
    if nb_erreurs == 0:
        print("VALIDATION REUSSIE : aucune anomalie structurelle ou metier detectee.")
    else:
        print(f"ATTENTION : {nb_erreurs} anomalie(s) detectee(s).")

    # 11. Export du rapport
    with pd.ExcelWriter(output_dir / "rapport_validation_dum.xlsx", engine="openpyxl") as writer:
        dist_regimes.to_excel(writer, sheet_name="Dist_Regimes")
        dist_provenance.to_excel(writer, sheet_name="Dist_Provenance")
        dist_transport.to_excel(writer, sheet_name="Dist_Transport")
        dist_marchandises.to_excel(writer, sheet_name="Dist_Marchandises")
        dist_origines.to_excel(writer, sheet_name="Dist_Origines")
        dist_nb_articles.to_excel(writer, sheet_name="Dist_Nb_Articles")
        table_provenance_transport.to_excel(writer, sheet_name="Prov_Transport")
        table_transport_bureau.to_excel(writer, sheet_name="Transport_Bureau")
        table_marchandise_origine.to_excel(writer, sheet_name="Marchandise_Origine")
        stats_numeriques.to_excel(writer, sheet_name="Stats_Numeriques")
        controle_total.to_excel(writer, sheet_name="Controle_Totaux", index=False)

    print()
    print("Rapport genere : rapport_validation_dum.xlsx")

    return nb_erreurs

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("outputs/reference/dum_synthetiques.xlsx"))
    parser.add_argument("--output", type=Path, default=Path("outputs/validation"))
    args = parser.parse_args()
    raise SystemExit(1 if validate(args.input, args.output) else 0)


if __name__ == "__main__":
    main()
