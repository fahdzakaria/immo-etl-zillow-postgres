# -*- coding: utf-8 -*-
from typing import Tuple

import pandas as pd

META_COLS = {
    "RegionID", "SizeRank", "RegionName", "RegionType",
    "StateName", "State", "Metro", "CountyName", "City", "Zip"
}


def validate_input_columns(df: pd.DataFrame) -> None:
    """
    Vérifie que le fichier contient les colonnes minimales attendues.
    """
    if "RegionID" not in df.columns:
        raise ValueError("CSV invalide: colonne obligatoire 'RegionID' absente.")

    date_cols = [
        col for col in df.columns
        if pd.Series([col]).str.match(r"^\d{4}-\d{2}(-\d{2})?$", na=False).iloc[0]
    ]
    if not date_cols:
        raise ValueError("CSV invalide: aucune colonne mensuelle (YYYY-MM ou YYYY-MM-DD) détectée.")

def read_raw_csv(path: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Lit le CSV Zillow ZHVI (format large: colonnes dates par mois).
    Retourne:
      - meta_df: colonnes d'info régionales
      - values_df: colonnes de valeurs (dates)
    """
    df = pd.read_csv(path, low_memory=False)
    validate_input_columns(df)
    meta_cols = [c for c in df.columns if c in META_COLS]
    value_cols = [c for c in df.columns if c not in META_COLS]

    meta_df = df[meta_cols].copy()
    values_df = df[value_cols].copy()
    return meta_df, values_df
