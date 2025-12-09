# -*- coding: utf-8 -*-
"""
Created on Tue Dec  9 23:15:05 2025

@author: saidi
"""



import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.title("Havlena & Odeh Material Balance – AI Dashboard")

# ============================================================
# 1) Upload Excel File
# ============================================================

uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx"])

if uploaded_file is not None:

    prod = pd.read_excel(uploaded_file, sheet_name="1")
    init = pd.read_excel(uploaded_file, sheet_name="2")

    st.subheader("Production Data")
    st.write(prod)

    st.subheader("Initial Conditions")
    st.write(init)

    # ============================================================
    # 2) Read Initial Conditions
    # ============================================================

    try:
        Pi  = float(init.loc[init["Property"] == "Initial Pressure", "Value"].iloc[0])
        phi = float(init.loc[init["Property"] == "porosity", "Value"].iloc[0])
        Swc = float(init.loc[init["Property"] == "Swc", "Value"].iloc[0])
        Cf  = float(init.loc[init["Property"] == "Cf", "Value"].iloc[0])
        Cw  = float(init.loc[init["Property"] == "Cw", "Value"].iloc[0])
    except:
        st.error("❌ تأكد من كتابة القيم في Sheet 2 بشكل صحيح")
        st.stop()

    # ============================================================
    # 3) Extract Boi, Rsi, Bgi
    # ============================================================

    Boi = prod["Bo (rb/STB)"].iloc[0]
    Rsi = prod["Rs (SCF/STB)"].iloc[0]
    Bgi = prod["Bg (rb/STB)"].iloc[0]

    # ============================================================
    # 4) Extract production columns
    # ============================================================

    P  = prod["P (psia)"].values
    Bo = prod["Bo (rb/STB)"].values
    Bg = prod["Bg (rb/STB)"].values
    Rs = prod["Rs (SCF/STB)"].values
    Np = prod["Np (MMSTB)"].values
    Gp = prod["Gp (MMSCF)"].values

    # Gas–oil ratio Rp
    Rp = Gp / Np

    # ============================================================
    # 5) Compute Havlena & Odeh Terms
    # ============================================================

    # F term
    F = Np * (Bo + (Rp - Rs) * Bg)
    F2 = Np * (Bo + (Rp - Rs) * Bg)
    # Eo
    Eo = (Bo - Boi) + (Rsi - Rs) * Bg

    # Eg
    Eg = ((Bg / Bgi) - 1) * Boi

    # Efw
    Efw = (Boi * (Cw * Swc + Cf) * (Pi - P)) / (1 - Swc)

    # Denominator
    D = (Eo + Efw)

    # HO X and Y
    X = (Eg + Efw) / D
    Y = F / D
    X2 = D
    Y2 = F2
    
    # ============================================================
    # 6) Regression (with normalization to avoid SVD issues)
    # ============================================================


    mask2 = np.isfinite(X2) & np.isfinite(Y2)
    X2 = X2[mask2]
    Y2 = Y2[mask2]
    

    Xn2 = (X2 - np.mean(X2)) / np.std(X2)
    Yn2 = (Y2 - np.mean(Y2)) / np.std(Y2)

    coeff = np.polyfit(Xn2, Yn2, 1)
    m_norm2 = coeff[0]
    N_norm2 = 0

# Convert back
    Nm2 = m_norm2 * (np.std(Y2) / np.std(X2))
    N2 = (np.mean(Y2) - Nm2 * np.mean(X2)) * -1

    st.subheader("📌 Regression Results")
    st.write("Nm =", Nm2)
    st.write("N =", N2)





    mask = np.isfinite(X) & np.isfinite(Y)
    X = X[mask]
    Y = Y[mask]
    Eo = Eo[mask]
    Efw = Efw[mask]
    Eg = Eg[mask]
    F = F[mask]
    D = D[mask]

    Xn = (X - np.mean(X)) / np.std(X)
    Yn = (Y - np.mean(Y)) / np.std(Y)

    coeff = np.polyfit(Xn, Yn, 1)
    m_norm = coeff[0]
    N_norm = coeff[1]

    # Convert back
    Nm = m_norm * (np.std(Y) / np.std(X))
    N = (np.mean(Y) - Nm * np.mean(X)) * -1

    st.subheader("📌 Regression Results")
    st.write("Nm =", Nm)
    st.write("N =", N)


     




    # Gas-cap check
    if Nm > 0:
        G = Nm * (Boi / Bgi)
        st.success("✓ Reservoir HAS a gas-cap")
        st.write("Estimated Gas-cap (G) =", G)
        
        
        Y_fit = Nm * X + N            # predicted Y
        F_fit = Y_fit * (Eo + Efw)    # return to real F

        E = Eo + Efw                  # x-axis variable

    # ترتيب النقاط قبل الرسم
        order = np.argsort(E)
        E_sorted = E[order]
        F_fit_sorted = F_fit[order]

    # ============================================================
    # 8) Plot results
    # ============================================================

        fig, ax = plt.subplots()
        ax.plot(E, Nm * E + N, color="red", label="Fit Line")
    
        ax.set_xlabel("E")
        ax.set_ylabel("F")
        ax.set_title("Havlena & Odeh Straight Line (Corrected)")
        ax.grid(True)
        ax.legend()

        st.pyplot(fig)

    else:
        st.info("✓ No gas-cap")
        N3 = Nm2
        st.write("Estimated Stoiip (N) =", N3)
        
        
        Y_fit = Nm2 * X2          # predicted Y
        F_fit = Y_fit     # return to real F

        E = D                  # x-axis variable

    # ترتيب النقاط قبل الرسم
        order = np.argsort(E)
        E_sorted = E[order]
        F_fit_sorted = F_fit[order]
        
        # ============================================================
        # 8) Plot results
        # ============================================================

        fig, ax = plt.subplots()
        ax.plot(E, N3 * E, color="red", label="Fit Line (No Gas Cap)")
        
        ax.set_xlabel("E")
        ax.set_ylabel("F")
        ax.set_title("Havlena & Odeh Straight Line (Corrected)")
        ax.grid(True)
        ax.legend()

        st.pyplot(fig)

   