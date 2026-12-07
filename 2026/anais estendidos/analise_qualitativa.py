import pandas as pd
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
import sys

# Nome do arquivo de saída para o relatório em TXT
RELATORIO_ARQUIVO = 'relatorio_qualitativo.txt'

# Classe auxiliar para duplicar a saída do print tanto para o terminal quanto para o arquivo txt
class Tee(object):
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, 'w', encoding='utf-8')

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()

# Redireciona a saída padrão para o arquivo e o terminal simultaneamente
sys.stdout = Tee(RELATORIO_ARQUIVO)

try:
    print("="*60)
    print("RELATÓRIO DE ANÁLISE QUALITATIVA E TEMÁTICA - SBSC (2006-2026)")
    print("="*60)

    # 1. Carregar o dataset unificado do SBSC
    print("\nCarregando o dataset...")
    df = pd.read_csv('sbsc_dataset_genero_completo_2006_2026_nomes_corrigidos.csv')

    print(f"\nTotal de artigos analisados: {len(df)}")
    print("Distribuição de Gênero na 1ª Autoria:")
    print(df['first_author_gender'].value_counts(dropna=False))

    # 2. Análise de Palavras-Chave por Gênero
    print("\n" + "="*60)
    print("ANÁLISE DE PALAVRAS-CHAVE POR GÊNERO (1ª Autoria)")
    print("="*60)

    keyword_cols = [f'{i}-keyword' for i in ['first', 'second', 'third', 'fourth', 'fifth']]

    for gender in ['Feminino', 'Masculino']:
        sub_df = df[df['first_author_gender'] == gender]
        keywords = []
        for col in keyword_cols:
            if col in sub_df.columns:
                keywords.extend(sub_df[col].dropna().tolist())
        
        # Normalizar para minúsculas e limpar espaços
        keywords = [str(k).strip().lower() for k in keywords if pd.notna(k)]
        counts = Counter(keywords)
        
        print(f"\nTop 10 Palavras-Chave ({gender}):")
        for kw, cnt in counts.most_common(10):
            print(f"  - {kw}: {cnt} ocorrências")

    # 3. Análise Temática de Resumos (TF-IDF em Português)
    print("\n" + "="*60)
    print("TERMOS MAIS RELEVANTES NOS RESUMOS (Português)")
    print("="*60)

    stop_words_pt_en = [
        'de', 'a', 'o', 'que', 'e', 'do', 'da', 'em', 'um', 'para', 'é', 'com', 'não', 
        'uma', 'os', 'no', 'se', 'na', 'por', 'mais', 'as', 'dos', 'como', 'mas', 'ao', 
        'ele', 'das', 'seu', 'sua', 'ou', 'quando', 'muito', 'nos', 'já', 'eu', 'também', 
        'só', 'pelo', 'pela', 'até', 'isso', 'ela', 'entre', 'depois', 'sem', 'mesmo', 
        'esse', 'seus', 'nas', 'num', 'pelos', 'pelas', 'qual', 'ser', 'este', 'dele', 
        'essas', 'esses', 'esta', 'estes', 'estas', 'aquele', 'aquela', 'aqueles', 'aquelas', 
        'isto', 'aquilo', 'estou', 'está', 'estamos', 'estão', 'estive', 'esteve', 'estivemos', 
        'estiveram', 'estava', 'estávamos', 'estavam', 'trabalho', 'artigo', 'este', 'sistemas', 
        'sistema', 'colaborativos', 'colaborativo', 'por', 'meio', 'apresenta', 'propõe', 
        'estudo', 'análise', 'resultados', 'como', 'uma', 'sobre', 'com', 'para', 'dos', 
        'das', 'nos', 'nas', 'foi', 'são', 'ser', 'sua', 'seu', 'suas', 'seus', 'the', 
        'and', 'to', 'of', 'in', 'for', 'is', 'this', 'that', 'we', 'an', 'are', 'with', 
        'as', 'by', 'on', 'from', 'at', 'it'
    ]

    pt_df = df[df['language'] == 'Português']

    for gender in ['Feminino', 'Masculino']:
        texts = pt_df[pt_df['first_author_gender'] == gender]['abstract'].dropna()
        vec = TfidfVectorizer(max_features=12, stop_words=stop_words_pt_en, ngram_range=(1, 2))
        X = vec.fit_transform(texts)
        print(f"\nTermos de maior destaque nos resumos ({gender}):")
        print(list(vec.get_feature_names_out()))

    print("\n" + "="*60)
    print("Análise qualitativa concluída com sucesso!")
    print(f"Resultados salvos em: {RELATORIO_ARQUIVO}")
    print("="*60)

finally:
    if isinstance(sys.stdout, Tee):
        sys.stdout.log.close()
        sys.stdout = sys.stdout.terminal
