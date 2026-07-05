import pandas as pd
import matplotlib.pyplot as plt

# Criando o dataframe com base nos dados fornecidos
data = {
    "Nome": ["Adão", "Sete", "Enos", "Quenã", "Maalalel", "Jarede", "Enoque", "Matusalém", "Lameque", "Noé",
             "Sem", "Arpaxade", "Selá", "Héber", "Pelegue", "Reú", "Serugue", "Naor", "Tera", "Abraão"],
    "Ano Nascimento": [4026, 3896, 3791, 3701, 3631, 3566, 3404, 3339, 3152, 2970,
                        2470, 2370, 2335, 2305, 2271, 2241, 2209, 2179, 2150, 2080],
    "Ano Morte": [3096, 2984, 2886, 2791, 2736, 2604, 3039, 2370, 2375, 2020,
                   1870, 1932, 1902, 1841, 2032, 2002, 1979, 2031, 1945, 1905]
}

df = pd.DataFrame(data)

# Criando o gráfico
plt.figure(figsize=(12, 6))
for i, row in df.iterrows():
    plt.plot([row["Ano Nascimento"], row["Ano Morte"]], [row["Nome"], row["Nome"]], marker='o', linestyle="-")

plt.xlabel("Ano")
plt.ylabel("Nome")
plt.title("Linha do Tempo das Gerações de Adão até Abraão")
plt.grid(axis="x", linestyle="--", alpha=0.7)
plt.gca().invert_xaxis()  # Invertendo o eixo para representar o tempo corretamente

# Exibir gráfico
plt.show()
