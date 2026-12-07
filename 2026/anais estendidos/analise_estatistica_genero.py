import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Configurar estilo dos gráficos
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 11

# 1. Carregar o dataset consolidado e tratado
df = pd.read_csv('sbsc_dataset_genero_completo_2006_2026_nomes_corrigidos.csv')

print("Processando dados e gerando relatório estatístico...")

# 2. Análise de Anais vs Anais Estendidos por Gênero da 1ª Autoria
crosstab_abs = pd.crosstab(df['category'], df['first_author_gender'])
crosstab_pct = pd.crosstab(df['category'], df['first_author_gender'], normalize='columns') * 100

# 3. Análise de Autoria Única (Trabalhos Exclusivos / Solo)
author_name_cols = [c for c in df.columns if c.endswith('-name')]
solos_femininos = 0
solos_masculinos = 0
for idx, row in df.iterrows():
    preenchidos = [col for col in author_name_cols if pd.notna(row[col]) and str(row[col]).strip() != '']
    if len(preenchidos) == 1:
        if row.get('first_author_gender') == 'Feminino':
            solos_femininos += 1
        elif row.get('first_author_gender') == 'Masculino':
            solos_masculinos += 1

total_solos = solos_femininos + solos_masculinos

# 4. Análise de Composição de Gênero das Equipes de Coautoria
gender_cols = [c for c in df.columns if c.endswith('_gender')]
homens_puros = 0
mulheres_puros = 0
mistos = 0

for idx, row in df.iterrows():
    generos_artigo = []
    for col in gender_cols:
        val = row.get(col)
        if pd.notna(val) and str(val).strip() in ['Masculino', 'Feminino']:
            generos_artigo.append(str(val).strip())
    
    if len(generos_artigo) == 0:
        continue
    
    if all(g == 'Masculino' for g in generos_artigo):
        homens_puros += 1
    elif all(g == 'Feminino' for g in generos_artigo):
        mulheres_puros += 1
    else:
        mistos += 1

total_equipes = homens_puros + mulheres_puros + mistos

# --- GERAÇÃO DO RELATÓRIO EM TEXTO ---
nome_arquivo_saida = 'relatorio_estatistico_genero.txt'
with open(nome_arquivo_saida, 'w', encoding='utf-8') as f:
    f.write("=== RELATÓRIO ESTATÍSTICO DE GÊNERO E PUBLICAÇÕES DO SBSC (2006-2026) ===\n\n")
    
    f.write("1. DISTRIBUIÇÃO DE GÊNERO DA PRIMEIRA AUTORIA POR CATEGORIA (ANAIS VS. ANAIS ESTENDIDOS)\n")
    f.write("-" * 85 + "\n")
    f.write("Valores Absolutos:\n")
    f.write(str(crosstab_abs) + "\n\n")
    f.write("Percentual por Gênero (Proporção interna de cada coluna):\n")
    f.write(str(crosstab_pct.round(2)) + "\n\n")
    
    f.write("2. ANÁLISE DE AUTORIA ÚNICA (TRABALHOS EXCLUSIVOS / SOLO)\n")
    f.write("-" * 85 + "\n")
    f.write(f"Total de artigos de autoria única identificados: {total_solos}\n")
    pct_solo_fem = (solos_femininos / total_solos) * 100 if total_solos > 0 else 0
    pct_solo_masc = (solos_masculinos / total_solos) * 100 if total_solos > 0 else 0
    f.write(f"- Autoria única feminina (exclusivos de mulheres): {solos_femininos} ({pct_solo_fem:.2f}%)\n")
    f.write(f"- Autoria única masculina (exclusivos de homens): {solos_masculinos} ({pct_solo_masc:.2f}%)\n\n")
    
    f.write("3. ANÁLISE DE COMPOSIÇÃO DE GÊNERO DAS EQUIPES DE AUTORIA (COAUTORIA)\n")
    f.write("-" * 85 + "\n")
    f.write(f"Total de artigos avaliados na composição: {total_equipes}\n")
    f.write(f"- Artigos puramente masculinos (100% homens na equipe): {homens_puros} ({(homens_puros/total_equipes)*100:.2f}%)\n")
    f.write(f"- Artigos puramente femininos (100% mulheres na equipe): {mulheres_puros} ({(mulheres_puros/total_equipes)*100:.2f}%)\n")
    f.write(f"- Artigos mistos (coautoria entre homens e mulheres): {mistos} ({(mistos/total_equipes)*100:.2f}%)\n\n")
    
    f.write("4. RESUMO GERAL DO DATASET\n")
    f.write("-" * 85 + "\n")
    f.write(f"Total de artigos na base unificada: {len(df)}\n")
    f.write(f"Total de Anais (completos): {(df['category'] == 'Anais').sum()}\n")
    f.write(f"Total de Anais Estendidos (relatos): {(df['category'] == 'Anais Estendidos').sum()}\n")
    f.write(f"Primeira autoria feminina total: {(df['first_author_gender'] == 'Feminino').sum()}\n")
    f.write(f"Primeira autoria masculina total: {(df['first_author_gender'] == 'Masculino').sum()}\n")

# --- GERAÇÃO DOS GRÁFICOS VISUAIS ---
print("Gerando gráficos visuais (PNG)...")

# Gráfico 1: Evolução Percentual da Primeira Autoria por Ano
plt.figure(figsize=(10, 6))
df_ano = df.groupby(['Ano_Publicacao', 'first_author_gender']).size().unstack(fill_value=0)
df_ano_pct = df_ano.div(df_ano.sum(axis=1), axis=0) * 100

if 'Feminino' in df_ano_pct.columns and 'Masculino' in df_ano_pct.columns:
    plt.plot(df_ano_pct.index, df_ano_pct['Feminino'], marker='o', color='#e74c3c', linewidth=2.5, label='1ª Autora (Mulheres %)')
    plt.plot(df_ano_pct.index, df_ano_pct['Masculino'], marker='s', color='#2980b9', linewidth=2.5, label='1º Autor (Homens %)')
    plt.title('Evolução Percentual da Primeira Autoria por Gênero no SBSC (2006–2026)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Ano de Publicação', fontsize=12)
    plt.ylabel('Percentual (%)', fontsize=12)
    plt.ylim(0, 100)
    plt.legend(frameon=True, facecolor='white', fontsize=11)
    plt.tight_layout()
    plt.savefig('evolucao_genero_anual.png', dpi=300)
    plt.close()

# Gráfico 2: Anais vs Anais Estendidos
plt.figure(figsize=(8, 6))
ax = crosstab_pct.T.plot(kind='bar', color=['#2980b9', '#e74c3c'], figsize=(8, 6), width=0.6)
plt.title('Distribuição de Veículos de Publicação por Gênero (1ª Autoria)', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Gênero da Primeira Autoria', fontsize=12)
plt.ylabel('Proporção Interna (%)', fontsize=12)
plt.xticks(rotation=0)
plt.ylim(0, 100)
plt.legend(['Anais (Completos)', 'Anais Estendidos (Relatos)'], frameon=True, facecolor='white')

for p in ax.patches:
    height = p.get_height()
    if height > 0:
        ax.annotate(f'{height:.1f}%',
                    (p.get_x() + p.get_width() / 2., height / 2),
                    ha='center', va='center',
                    color='white', fontweight='bold', fontsize=11)

plt.tight_layout()
plt.savefig('anais_vs_estendidos_genero.png', dpi=300)
plt.close()

# Gráfico 3: Composição das Equipes de Coautoria
plt.figure(figsize=(8, 6))
equipes_labels = ['Puramente Masculinas\n(100% Homens)', 'Puramente Femininas\n(100% Mulheres)', 'Mistas\n(Homens e Mulheres)']
equipes_valores = [homens_puros, mulheres_puros, mistos]
cores_equipes = ['#3498db', '#e74c3c', '#2ecc71']

bars = plt.bar(equipes_labels, equipes_valores, color=cores_equipes, width=0.55, edgecolor='grey', alpha=0.85)
plt.title('Composição de Gênero das Equipes de Coautoria nos Artigos', fontsize=14, fontweight='bold', pad=15)
plt.ylabel('Número de Artigos', fontsize=12)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + 5, f'{yval} ({yval/sum(equipes_valores)*100:.1f}%)', ha='center', va='bottom', fontweight='bold', fontsize=10)

plt.ylim(0, max(equipes_valores) * 1.15)
plt.tight_layout()
plt.savefig('composicao_equipes_coautoria.png', dpi=300)
plt.close()

print("Script executado com sucesso! Todos os arquivos PNG e o relatório TXT foram gerados.")
