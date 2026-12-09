# python -m streamlit run Somelier_1.py (spustit takto)
import streamlit as st # musi se nainstalovat
import pandas as pd

st.set_page_config(page_title="Sommelier App", page_icon="🍺", layout="wide")

# z kosmetickych duvodu, velikost pisma u textu - tyka se hlavne textu pod st.title x st.header x st.subheader x st.write
st.markdown("""
<style>
    /* Běžný text */
    .stApp p {
        font-size: 20px
    }

    /* Hlavní nadpis */
    h1 {
        font-size: 48px !important;
    }

    /* Podnadpisy */
    h2 {
        font-size: 32px !important;
    }

    h3 {
        font-size: 26px !important;
    }
</style>
""", unsafe_allow_html=True)

# hlavicka
st.title("🍺 Sommelier App")
st.write("Virtuální pivní someliér")


# Nacteni dat - cele tabulky, raman_vzdalenosti, its_vzdalenosti
df = pd.read_excel("Database_BeerBank_BeerDeCoded.xlsx")
raman_matice = pd.read_excel("raman_vzdalenosti.xlsx", index_col=0) # prvni sloupec jsou nazvy piv
its_matice = pd.read_excel("its_vzdalenosti.xlsx", index_col=0) 

df.columns = df.columns.str.strip()


# uprava biologickych matic v excelu
def uprav_nazev(nazev):
    return str(nazev).strip().replace("."," ").casefold() # vytvorili se . misto mezer

# Sjednoceni nazvu
raman_matice.index = [uprav_nazev(n) for n in raman_matice.index]
raman_matice.columns = [uprav_nazev(n) for n in raman_matice.columns]

its_matice.index = [uprav_nazev(n) for n in its_matice.index]
its_matice.columns = [uprav_nazev(n) for n in its_matice.columns]


# ITS: neprazdna hodnota z hlavni tabulky
its = (df["ITS"].notna() & df["ITS"].astype(str).str.strip().ne(""))

# Raman: pouze GLS_MUltiple & GLS_Single
raman = (df["Raman"].astype("string").str.strip().str.lower().isin(["gls_multiple", "gls_single"]))

# Ulozeni informace o dostupnosti
df["ma_ITS"] = (its & df["Beer-name"].map(uprav_nazev).isin(its_matice.index))
df["ma_Raman"] = (raman & df["Beer-name"].map(uprav_nazev).isin(raman_matice.index))


# Prehled databeza - s kolika pivami pracujeme
st.subheader("Přehlednost databáze")

st.write("Celkem piv", len(df))
st.write("Piva s ITS", int(df["ma_ITS"].sum()))
st.write("Piva s Raman", int(df["ma_Raman"].sum()))
st.write("Piva s obojím", int((df["ma_ITS"] & df["ma_Raman"]).sum()))

# Kriteria porovnani
st.subheader("Kriteria porovnani")
kriterium = st.radio("Podle čeho porovávat?", ["Chemické složení", "Kvasinky", "Obojí"])

# Nastaveni vah pri ITS a Raman
if kriterium == "Obojí":
    vaha_raman = st.slider("Váha Ramanových dat (%)", min_value=0, max_value=100, value=50, step=5)
    vaha_its = 100 - vaha_raman

    st.write(f"Raman: {vaha_raman} %")
    st.write(f"ITS: {vaha_its} %")

if kriterium == "Chemické složení":
    dostupna = df[df["ma_Raman"]]
elif kriterium == "Kvasinky":
    dostupna = df[df["ma_ITS"]]
else:
    dostupna = df[df["ma_ITS"] & df["ma_Raman"]]
   
st.subheader("Dostupná piva pro porovnání")


# uprava hlavni tabulky - bez skrytych sloupcu (D-N)
sloupce_ke_skryti = df.columns[3:14]

st.dataframe(dostupna.drop(columns=sloupce_ke_skryti), use_container_width=True)

# aby mohl uzivatel vybrat pivo
st.subheader("Vyber pivo")
if not dostupna.empty:
    vybrane_pivo = st.selectbox("Vyber pivo",dostupna["Beer-name"].dropna().unique())
    st.write(f"Vybrané pivo: {vybrane_pivo}")
else:
    st.warning("Není dostupné žádné pivo pro vybrané kritérium.")


# Smer porovnani (nejpodobnejsi x nejodlisnejsi)
smer = st.radio("Co chceme najít?", ["Nejpodobnější", "Nejodlišnější"])

pocet = st.slider("Počet výsledků", min_value=1, max_value=5, value=3)


# tlacitko Najit piva
if st.button("Najít piva"):
    if dostupna.empty:
        st.warning("Nejsou dostupná žádná piva.")

    else:
        # Pivo vybrane uzivatelem
        pivo = uprav_nazev(vybrane_pivo)

        # Piva, ktera muzeme porovnat
        platna_piva = {uprav_nazev(n) for n in dostupna["Beer-name"].dropna()}

        # Raman
        if kriterium == "Chemické složení":
            if pivo not in raman_matice.index:
                st.error("Pivo není v Ramanově biologické matici")
                st.stop()

            vzdalenosti = raman_matice.loc[pivo]

        # ITS
        elif kriterium == "Kvasinky":
            if pivo not in its_matice.index:
                st.error("Pivo není v ITS biologické matici")
                st.stop()
            
            vzdalenosti = its_matice.loc[pivo]

        # Oboji
        else:
            if pivo not in raman_matice.index or pivo not in its_matice.index:
                st.error("Pivo není v obou maticích.")
                st.stop()

            raman_vzd = raman_matice.loc[pivo]
            its_vzd = its_matice.loc[pivo]

            spolecna_matice = raman_vzd.index.intersection(its_vzd.index)

            vzdalenosti = ( (vaha_raman / 100) * raman_vzd.loc[spolecna_matice] +
                           (vaha_its / 100) * its_vzd.loc[spolecna_matice])


        # Odstraneni vybraneho piva
        vzdalenosti = vzdalenosti.drop(pivo, errors="ignore")

        # Piva z hlavni databaze
        vzdalenosti = vzdalenosti[vzdalenosti.index.isin(platna_piva)]

        # Seradit podle vzdalenosti
        vzdalenosti = vzdalenosti.dropna()
        vzdalenosti = vzdalenosti.sort_values(ascending = (smer == "Nejpodobnější"))

        # Vyber pozadovaneho poctu piv
        vysledky = vzdalenosti.head(pocet)

        # Zobrazeni vysledku
        st.subheader("Doporučená piva")

        if vysledky.empty:
            st.warning("Nebyly nalezena další piva.")
        else:
            st.dataframe(vysledky.rename("Vzdálenost"))
