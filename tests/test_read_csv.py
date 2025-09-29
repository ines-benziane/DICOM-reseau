from pseudonymization.csv_reader import read_mappings

mes_mappings = read_mappings("mappings.csv")
print("\nDictionnaire final :")
print(mes_mappings)

if "Jean Dupont" in mes_mappings:
    print(f"\n Jean Dupont trouvé : {mes_mappings['Jean Dupont']}")