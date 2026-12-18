# Decoding Beer: Integrating Mycobiome and Raman Spectroscopy for Food Technology Applications

## Sommelier
Virtuální pivní sommelier využívá knihovnu streamlit v pythonu. 
Vstupními daty jsou vzdálenostní matice a tabulka "Database_BeerBank_BeerDeCoded.xlsx".

Metoda doporučování piv je založena na maticích vzdáleností. Pro výběr piv na základě kvasinek (ITS dat) využívá dokument "its_vzdalenosti.xlsx". Pro výběr piv na základě chemického složení (Ramanova spektroskopie) využívá dokument "raman_vzdalenosti.xlsx". Pro výběr piv podle obojího (ITS data a Ramanova spektroskopie) jsme využili vážený průměr, jehož váhy (resp. váhu Ramanovy spektroskopie) si uživatel navolí sám v procentech. Váha ITS dat se pak dopočítá do 100 %.  
