# -*- coding: utf-8 -*-
import pandas as pd
from typing import Tuple

def reshape_long(meta_df: pd.DataFrame, values_df: pd.DataFrame) -> pd.DataFrame:
    """
    Passe du format large (1 colonne par mois) au format long (dt, zhvi).
    Garde l'identité régionale et normalise les dates.
    """
    # S'assurer qu'il existe un identifiant stable
    if "RegionID" not in meta_df.columns:
        raise ValueError("Colonne 'RegionID' manquante dans le CSV.")

    # Melt des colonnes de dates
    long_df = values_df.copy()
    long_df["RegionID"] = meta_df["RegionID"].values
    long_df = long_df.melt(id_vars=["RegionID"], var_name="dt", value_name="zhvi")

    # Certaines colonnes non-date peuvent s'être glissées -> filtrer
    # Zillow a des colonnes dates au format YYYY-MM ou YYYY-MM-DD
    long_df = long_df[long_df["dt"].str.match(r"^\d{4}-\d{2}(-\d{2})?$", na=False)]

    # Convertir en datetime → date (premier du mois)
    long_df["dt"] = pd.to_datetime(long_df["dt"], errors="coerce")
    long_df["dt"] = long_df["dt"].dt.to_period("M").dt.to_timestamp()

    # Types
    long_df["zhvi"] = pd.to_numeric(long_df["zhvi"], errors="coerce")

    # Join avec métadonnées utiles
    keep_meta = ["RegionID","RegionName","RegionType","StateName","State","Metro","CountyName","City","Zip","SizeRank"]
    keep_meta = [c for c in keep_meta if c in meta_df.columns]
    meta_slim = meta_df[keep_meta].drop_duplicates("RegionID")

    out = long_df.merge(meta_slim, on="RegionID", how="left")

    # Colonnes normalisées
    out.rename(columns={
        "RegionID": "region_id",
        "RegionName": "region_name",
        "RegionType": "type",
        "StateName": "state_name",
        "State": "state_abbr",
        "Metro": "metro",
        "CountyName": "county_name",
        "City": "city",
        "Zip": "zip"
    }, inplace=True)

    return out

def add_growth_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute variations mensuelles et annuelles par région.
    """
    df = df.sort_values(["region_id","dt"]).copy()
    df["zhvi_mom"] = df.groupby("region_id")["zhvi"].pct_change(1)
    df["zhvi_yoy"] = df.groupby("region_id")["zhvi"].pct_change(12)
    return df

def split_dimensions(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Sépare en deux tables: regions (dimension) et prices_monthly (faites).
    """
    regions_cols = ["region_id","region_name","state_name","state_abbr","metro","county_name","city","zip","type","SizeRank"]
    regions_cols = [c for c in regions_cols if c in df.columns]
    regions = df[regions_cols].drop_duplicates("region_id").copy()
    if "SizeRank" in regions.columns:
        regions.rename(columns={"SizeRank":"size_rank"}, inplace=True)

    prices = df[["region_id","dt","zhvi"]].copy()
    return regions, prices
