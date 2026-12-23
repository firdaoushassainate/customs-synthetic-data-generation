"""Rule-based synthetic DUM declarations and articles.

Original internship generation rules; portfolio refactoring adds a path-safe CLI.
All probabilities and monetary parameters are experimental assumptions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import List
import math
import argparse
from pathlib import Path

import numpy as np
import pandas as pd


# =========================================================
# 1. PARAMÈTRES GÉNÉRAUX
# =========================================================

SEED = 42
N_DECLARATIONS = 1000
DATE_DEBUT = date(2025, 1, 1)
DATE_FIN = date(2025, 12, 31)

rng = np.random.default_rng(SEED)


# =========================================================
# 2. RÉFÉRENTIELS ET DISTRIBUTIONS SYNTHÉTIQUES
#    IMPORTANT : ces probabilités sont des hypothèses
#    expérimentales, pas des statistiques officielles ADII.
# =========================================================

REGIMES = {
    "REG01": 0.70,  # Mise à la consommation
    "REG02": 0.15,  # Admission temporaire
    "REG03": 0.10,  # Entrepôt
    "REG04": 0.05,  # Autre régime retenu
}

PAYS_PROVENANCE = {
    "CN": 0.25,
    "ES": 0.20,
    "FR": 0.15,
    "TR": 0.10,
    "DE": 0.10,
    "IT": 0.08,
    "US": 0.07,
    "AE": 0.05,
}

NB_ARTICLES = {
    1: 0.40,
    2: 0.30,
    3: 0.15,
    4: 0.10,
    5: 0.05,
}

MARCHANDISES = {
    "M01": 0.25,  # Produits électroniques
    "M02": 0.20,  # Textiles / habillement
    "M03": 0.20,  # Machines / équipements
    "M04": 0.20,  # Produits agroalimentaires
    "M05": 0.15,  # Automobile / pièces
}

MODES_PAR_PROVENANCE = {
    "CN": {"MAR": 0.80, "AIR": 0.20},
    "US": {"MAR": 0.80, "AIR": 0.20},
    "AE": {"MAR": 0.80, "AIR": 0.20},
    "TR": {"MAR": 0.65, "ROU": 0.25, "AIR": 0.10},
    "ES": {"MAR": 0.45, "ROU": 0.40, "AIR": 0.15},
    "FR": {"MAR": 0.45, "ROU": 0.40, "AIR": 0.15},
    "DE": {"MAR": 0.45, "ROU": 0.40, "AIR": 0.15},
    "IT": {"MAR": 0.45, "ROU": 0.40, "AIR": 0.15},
}

BUREAUX_PAR_MODE = {
    "MAR": {
        "BUR_CASA_PORT": 0.40,
        "BUR_TANGER_PORT": 0.35,
        "BUR_AGADIR_PORT": 0.15,
        "BUR_NADOR_PORT": 0.10,
    },
    "AIR": {
        "BUR_CASA_AIR": 1.00,
    },
    "ROU": {
        "BUR_TANGER_ROUTE": 1.00,
    },
}

ORIGINES_PAR_MARCHANDISE = {
    "M01": {"CN": 0.55, "DE": 0.15, "US": 0.10, "FR": 0.10, "IT": 0.10},
    "M02": {"TR": 0.35, "CN": 0.30, "ES": 0.15, "IT": 0.10, "FR": 0.10},
    "M03": {"DE": 0.30, "CN": 0.30, "IT": 0.15, "FR": 0.15, "US": 0.10},
    "M04": {"ES": 0.30, "FR": 0.20, "TR": 0.20, "IT": 0.15, "US": 0.15},
    "M05": {"DE": 0.30, "FR": 0.25, "ES": 0.20, "TR": 0.15, "CN": 0.10},
}

POIDS_MEDIAN_KG = {
    "M01": 150.0,
    "M02": 500.0,
    "M03": 1200.0,
    "M04": 2000.0,
    "M05": 800.0,
}

PRIX_MOYEN_MAD_PAR_KG = {
    "M01": 300.0,
    "M02": 80.0,
    "M03": 150.0,
    "M04": 30.0,
    "M05": 120.0,
}


# =========================================================
# 3. FONCTIONS UTILITAIRES
# =========================================================

def tirage_pondere(distribution: dict):
    """Draw one category according to a synthetic probability table."""
    valeurs = list(distribution.keys())
    probabilites = list(distribution.values())
    return rng.choice(valeurs, p=probabilites)


def generer_date() -> date:
    """Sample a date uniformly within the configured 2025 interval."""
    nb_jours = (DATE_FIN - DATE_DEBUT).days
    decalage = int(rng.integers(0, nb_jours + 1))
    return DATE_DEBUT + timedelta(days=decalage)


def generer_poids(code_marchandise: str) -> float:
    """Poids positif suivant une distribution log-normale."""
    mediane = POIDS_MEDIAN_KG[code_marchandise]
    sigma = 0.55
    poids = rng.lognormal(mean=math.log(mediane), sigma=sigma)
    return round(max(poids, 0.01), 2)


def generer_valeur_article(code_marchandise: str, poids_kg: float) -> float:
    """Valeur = poids × prix unitaire synthétique variable."""
    prix_moyen = PRIX_MOYEN_MAD_PAR_KG[code_marchandise]
    facteur = rng.lognormal(mean=0.0, sigma=0.25)
    prix_unitaire = prix_moyen * facteur
    valeur = poids_kg * prix_unitaire
    return round(max(valeur, 0.01), 2)


# =========================================================
# 4. MODÈLE POO
# =========================================================

@dataclass
class ArticleDUM:
    """One generated line item, linked to a synthetic declaration ID."""
    id_article: str
    id_declaration: str
    code_marchandise: str
    pays_origine_article: str
    poids_net_article_kg: float
    valeur_article_mad: float

    def valider(self) -> list[str]:
        erreurs = []

        if self.code_marchandise not in MARCHANDISES:
            erreurs.append("code_marchandise invalide")

        if self.pays_origine_article not in PAYS_PROVENANCE:
            erreurs.append("pays_origine_article invalide")

        if self.poids_net_article_kg <= 0:
            erreurs.append("poids_net_article_kg doit être > 0")

        if self.valeur_article_mad <= 0:
            erreurs.append("valeur_article_mad doit être > 0")

        return erreurs


@dataclass
class DeclarationDUM:
    """A synthetic declaration with one or more articles and a derived total."""
    id_declaration: str
    date_enregistrement: date
    code_regime_douanier: str
    code_bureau_douane: str
    pays_provenance: str
    code_mode_transport: str
    articles: List[ArticleDUM] = field(default_factory=list)

    @property
    def valeur_totale_declaree_mad(self) -> float:
        # Variable dérivée : elle n'est jamais tirée aléatoirement.
        return round(sum(a.valeur_article_mad for a in self.articles), 2)

    def valider(self) -> list[str]:
        erreurs = []

        if not (DATE_DEBUT <= self.date_enregistrement <= DATE_FIN):
            erreurs.append("date_enregistrement hors période")

        if self.code_regime_douanier not in REGIMES:
            erreurs.append("code_regime_douanier invalide")

        if self.pays_provenance not in PAYS_PROVENANCE:
            erreurs.append("pays_provenance invalide")

        modes_valides = MODES_PAR_PROVENANCE.get(self.pays_provenance, {})
        if self.code_mode_transport not in modes_valides:
            erreurs.append("mode_transport incohérent avec la provenance")

        bureaux_valides = BUREAUX_PAR_MODE.get(self.code_mode_transport, {})
        if self.code_bureau_douane not in bureaux_valides:
            erreurs.append("bureau_douane incohérent avec le mode_transport")

        if len(self.articles) < 1:
            erreurs.append("une déclaration doit contenir au moins un article")

        if self.valeur_totale_declaree_mad <= 0:
            erreurs.append("valeur_totale_declaree_mad doit être > 0")

        for article in self.articles:
            erreurs.extend(
                f"{article.id_article}: {erreur}"
                for erreur in article.valider()
            )

        return erreurs


# =========================================================
# 5. GÉNÉRATEUR
# =========================================================

class GenerateurDUM:
    """Generate declarations with conditional categorical and numeric rules."""

    def generer_article(
        self,
        id_declaration: str,
        numero_article: int
    ) -> ArticleDUM:

        code_marchandise = tirage_pondere(MARCHANDISES)

        pays_origine = tirage_pondere(
            ORIGINES_PAR_MARCHANDISE[code_marchandise]
        )

        poids = generer_poids(code_marchandise)

        valeur = generer_valeur_article(
            code_marchandise,
            poids
        )

        return ArticleDUM(
            id_article=f"{id_declaration}-A{numero_article:02d}",
            id_declaration=id_declaration,
            code_marchandise=code_marchandise,
            pays_origine_article=pays_origine,
            poids_net_article_kg=poids,
            valeur_article_mad=valeur,
        )

    def generer_declaration(self, numero: int) -> DeclarationDUM:
        id_declaration = f"DUM-2025-{numero:06d}"

        pays_provenance = tirage_pondere(PAYS_PROVENANCE)

        mode_transport = tirage_pondere(
            MODES_PAR_PROVENANCE[pays_provenance]
        )

        bureau = tirage_pondere(
            BUREAUX_PAR_MODE[mode_transport]
        )

        nb_articles = int(tirage_pondere(NB_ARTICLES))

        declaration = DeclarationDUM(
            id_declaration=id_declaration,
            date_enregistrement=generer_date(),
            code_regime_douanier=tirage_pondere(REGIMES),
            code_bureau_douane=bureau,
            pays_provenance=pays_provenance,
            code_mode_transport=mode_transport,
        )

        for numero_article in range(1, nb_articles + 1):
            declaration.articles.append(
                self.generer_article(
                    id_declaration,
                    numero_article
                )
            )

        return declaration

    def generer_dataset(self, n: int) -> list[DeclarationDUM]:
        return [
            self.generer_declaration(numero)
            for numero in range(1, n + 1)
        ]


# =========================================================
# 6. GÉNÉRATION
# =========================================================

def generate(output_dir: Path, n: int = N_DECLARATIONS, seed: int = SEED):
    """Generate, validate and export synthetic tables; return both DataFrames."""
    if n < 1:
        raise ValueError("n must be positive")
    global rng
    rng = np.random.default_rng(seed)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    generateur = GenerateurDUM()
    declarations = generateur.generer_dataset(n)


    # =========================================================
    # 7. VALIDATION
    # =========================================================

    erreurs_validation = []

    for declaration in declarations:
        erreurs = declaration.valider()

        if erreurs:
            erreurs_validation.append({
                "id_declaration": declaration.id_declaration,
                "erreurs": " | ".join(erreurs),
            })

    if erreurs_validation:
        raise ValueError(
            f"ATTENTION : {len(erreurs_validation)} "
            "déclaration(s) invalide(s)."
        )
    else:
        print(
            "Validation réussie : toutes les déclarations "
            "respectent les règles définies."
        )


    # =========================================================
    # 8. TRANSFORMATION EN TABLES
    # =========================================================

    lignes_declarations = []
    lignes_articles = []

    for declaration in declarations:

        lignes_declarations.append({
            "id_declaration": declaration.id_declaration,
            "date_enregistrement":
                declaration.date_enregistrement.isoformat(),
            "code_regime_douanier":
                declaration.code_regime_douanier,
            "code_bureau_douane":
                declaration.code_bureau_douane,
            "pays_provenance":
                declaration.pays_provenance,
            "code_mode_transport":
                declaration.code_mode_transport,
            "valeur_totale_declaree_mad":
                declaration.valeur_totale_declaree_mad,
        })

        for article in declaration.articles:
            lignes_articles.append({
                "id_article": article.id_article,
                "id_declaration": article.id_declaration,
                "code_marchandise": article.code_marchandise,
                "pays_origine_article":
                    article.pays_origine_article,
                "poids_net_article_kg":
                    article.poids_net_article_kg,
                "valeur_article_mad":
                    article.valeur_article_mad,
            })


    df_declarations = pd.DataFrame(lignes_declarations)
    df_articles = pd.DataFrame(lignes_articles)


    # =========================================================
    # 9. EXPORT
    # =========================================================

    # Le séparateur ";" et utf-8-sig facilitent l'ouverture dans Excel.
    df_declarations.to_csv(
        output_dir / "declarations_dum_synthetiques.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig",
    )

    df_articles.to_csv(
        output_dir / "articles_dum_synthetiques.csv",
        sep=";",
        index=False,
        encoding="utf-8-sig",
    )

    # Export Excel optionnel.
    try:
        with pd.ExcelWriter(
            output_dir / "dum_synthetiques.xlsx",
            engine="openpyxl"
        ) as writer:

            df_declarations.to_excel(
                writer,
                sheet_name="DECLARATION_DUM",
                index=False,
            )

            df_articles.to_excel(
                writer,
                sheet_name="ARTICLE_DUM",
                index=False,
            )

        excel_ok = True

    except ModuleNotFoundError:
        excel_ok = False


    # =========================================================
    # 10. RÉSUMÉ
    # =========================================================

    print()
    print(f"Nombre de déclarations : {len(df_declarations)}")
    print(f"Nombre d'articles      : {len(df_articles)}")

    print()
    print("Fichiers CSV générés :")
    print("- declarations_dum_synthetiques.csv")
    print("- articles_dum_synthetiques.csv")

    if excel_ok:
        print("- dum_synthetiques.xlsx")

    print()
    print("Aperçu DECLARATION_DUM :")
    print(df_declarations.head())

    print()
    print("Aperçu ARTICLE_DUM :")
    print(df_articles.head())

    return df_declarations, df_articles

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/reference"))
    parser.add_argument("--n-declarations", type=int, default=N_DECLARATIONS)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    generate(args.output, args.n_declarations, args.seed)


if __name__ == "__main__":
    main()
