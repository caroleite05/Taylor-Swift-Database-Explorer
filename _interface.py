import sqlite3
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, Listbox, PhotoImage
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

# Caminho para o banco de dados 
db_path = "taylor_swift.db"

# Variáveis globais de paginação da página principal de tabelas
current_page = 1
total_pages = 1

# Variáveis globais de paginação do SQL
current_page_sql = 1
total_pages_sql = 1
sql_rows = []
sql_columns = []

# Lista de histórico de queries
query_history_list = []

# Queries pré-feitas organizadas em 3 níveis de dificuldade: Fácil, Médio e Difícil
pre_made_queries = [
    {"query": "select * FROM Musicas ORDER BY titulo;", "dificuldade": "Fácil", "objetivo": "Liste todas as músicas com informações completas. Os resultados devem ser ordenados pelo nome da música."},
    {"query": "select titulo from musicas where musicaid not in ( select musicaid from musicas where lower(letra) like '%then%' ) order by titulo;", "dificuldade": "Fácil", "objetivo": "Liste as músicas que não contém a palavra ‘then’ na letra. Os resultados devem estar ordenados pelo nome da música."},
    {"query": "select a.titulo as album, min(m.data_lancamento) as data_lancamento from albuns a join musicas m on a.albumid = m.albumid group by a.albumid, a.titulo having min(m.data_lancamento) > '2000-06-17' order by a.titulo asc;", "dificuldade": "Fácil", "objetivo": "Liste os álbuns lançados após a data 17-06-2000. Apresente o nome dos álbuns e a sua data de lançamento. Ordene o resultado por o nome de álbum."},
    {"query": "select p.nome as artista, a.titulo as album, count(m.musicaid) as total_musicas from musicas m join albuns a on a.albumid = m.albumid join contribuicoes c on c.musicaid = m.musicaid join pessoas p on p.pessoaid = c.pessoaid group by artista, a.titulo order by p.nome, a.titulo;", "dificuldade": "Fácil", "objetivo": "Quantas músicas cada artista possui em cada álbum? Apresente o nome dos artistas, o nome do álbum e o número total de músicas para cada combinação."},
    
    {"query": "select a.titulo as album, sum(m.numero_visualizacoes) as total_visualizacoes from albuns a join musicas m on a.albumid = m.albumid group by a.titulo order by total_visualizacoes desc limit 5;", "dificuldade": "Médio", "objetivo": "Obtenha os 5 álbuns com maior número de visualizações nas músicas."},
    {"query": "select a.titulo as album, m.titulo as musica, m.numero_visualizacoes as visualizacoes from albuns a join musicas m on a.albumid = m.albumid where (m.numero_visualizacoes = (select max(numero_visualizacoes) from musicas));", "dificuldade": "Médio", "objetivo": "Identifique o álbum que possui a música com o maior número de visualizações. Apresente o título do álbum, o título da música e o número de visualizações."},
    {"query": "select avg(numero_musicas) as media_musicas from (select a.albumid, count(m.musicaid) as numero_musicas from albuns a join musicas m on a.albumid = m.albumid group by a.albumid having count(m.musicaid) > 10) as albuns_musicas", "dificuldade": "Médio", "objetivo": "Indique o número médio de musicas por álbum, considerando apenas álbuns com mais de 10 músicas."},
    {"query": "with max_visualizacoes as (select m.categoria as categoria, max(m.numero_visualizacoes) as max_visualizacoes from musicas m group by m.categoria) select m.categoria, m.titulo as musica, m.numero_visualizacoes from musicas m join max_visualizacoes mxv on m.categoria = mxv.categoria where m.numero_visualizacoes = mxv.max_visualizacoes order by m.categoria asc", "dificuldade": "Médio", "objetivo": "Liste as músicas mais populares de cada categoria. Apresente a categoria, a música e o número de visualizações. Ordene pelo nome de categoria."},

    {"query": "select distinct p.nome as artista, e.etiqueta, sum(m.numero_visualizacoes) as total_visualizacoes from pessoas p join contribuicoes c on p.pessoaid = c.pessoaID join musicas m on c.musicaid = m.musicaid join associacoes a on a.musicaid = m.musicaid join etiquetas e on a.etiquetaid = e.etiquetaid where e.etiqueta in ('Country Pop', 'Rock') group by p.pessoaid, p.nome order by total_visualizacoes desc limit 3; ", "dificuldade": "Difícil", "objetivo": "Indique os 3 artistas distintos cujas músicas têm o maior número total de visualizações e tenham como etiqueta ‘Pop’ ou ‘Rock’. Apresente o nome do artista, etiqueta e total de visualizações por ordem decrescente."},
    {"query": "with escritores as (select m.musicaid, m.titulo as musica, p.pessoaid, p.nome as escritor from musicas m join contribuicoes c on m.musicaid = c.musicaid join pessoas p on c.pessoaid = p.pessoaid where c.funcao = 'Escritor' ), produtores as ( select m.musicaid, m.titulo as musica, p.pessoaid, p.nome as produtor from musicas m join contribuicoes c on m.musicaid = c.musicaid join pessoas p on c.pessoaid = p.pessoaid where c.funcao = 'Produtor' ) select distinct e.escritor, p.produtor from escritores e join produtores p on e.musicaid = p.musicaid where e.pessoaid != p.pessoaid order by e.escritor;", "dificuldade": "Difícil", "objetivo": "Liste os pares (escritor, produtor) existentes, excluindo os pares em que o escritor e o produtor são a mesma pessoa. Ordene os escritores por ordem alfabética."},
    {"query": "with percentagem as (select numero_visualizacoes from musicas order by numero_visualizacoes desc limit (select round(count(*)*(20/100.0)) from musicas)) select titulo, numero_visualizacoes from musicas where numero_visualizacoes >= (select min(numero_visualizacoes) from percentagem) order by numero_visualizacoes desc;", "dificuldade": "Difícil", "objetivo": "Identifique as músicas que pertencem aos 20% mais populares em termos de número de visualizações."},
    {"query": "select titulo from albuns where albumid in (select albumid from musicas where albumid not in ( select albumid from musicas where albumid not in (select musicaid from musicas where numero_visualizacoes > 10000)));", "dificuldade": "Difícil", "objetivo": "Quais são os álbuns que possuem músicas e todas as músicas pertencentes ao álbum são populares (considerando como populares as músicas com mais de 100.000 visualizações)."}
]

def go_home():
    main_frame.pack_forget()
    graph_frame.pack_forget()
    search_frame.pack_forget()
    sql_frame.pack_forget()
    pre_made_queries_frame.pack_forget()
    home_frame.pack(fill="both", expand=True)

def go_to_pre_made_queries():
    home_frame.pack_forget()
    main_frame.pack_forget()
    graph_frame.pack_forget()
    search_frame.pack_forget()
    sql_frame.pack_forget()
    pre_made_queries_frame.pack(fill="both", expand=True)

def go_back_to_sql():
    pre_made_queries_frame.pack_forget()
    sql_frame.pack(fill="both", expand=True)

def load_pre_made_query(index):
    selected_query = pre_made_queries[index]
    # Carrega a query no campo de texto do frame SQL
    query_text_sql.delete("1.0", "end")
    query_text_sql.insert("end", selected_query["query"])
    # Atualiza labels de dificuldade e objetivo no frame de queries pré-feitas
    difficulty_label.config(text=f"Dificuldade Selecionada: {selected_query['dificuldade']}")
    objective_label.config(text=f"Objetivo: {selected_query['objetivo']}")

def load_table_details(table_name):
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns_info = cursor.fetchall()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        record_count = cursor.fetchone()[0]
        connection.close()

        details_text.delete("1.0", "end")
        details_text.insert("end", f"Detalhes da Tabela: {table_name}\n\n")
        details_text.insert("end", "Colunas:\n")
        for col in columns_info:
            details_text.insert("end", f"  - {col[1]} ({col[2]})\n")
        details_text.insert("end", f"\nNúmero de Registros: {record_count}\n")
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível carregar os detalhes: {e}")

def load_table_data(table_name, page=1, page_size=20):
    global total_pages
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        total_records = cursor.fetchone()[0]
        total_pages = (total_records + page_size - 1) // page_size

        offset = (page - 1) * page_size
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {page_size} OFFSET {offset}")
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        connection.close()

        table_tree.delete(*table_tree.get_children())
        table_tree["columns"] = columns

        for col in columns:
            table_tree.heading(col, text=col, anchor="w")
            table_tree.column(col, anchor="w", width=150)

        for row in rows:
            table_tree.insert("", "end", values=row)

        pagination_label.config(text=f"Página: {page} de {total_pages}")
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível carregar os dados: {e}")

def change_page(direction):
    global current_page
    if direction == "next" and current_page < total_pages:
        current_page += 1
    elif direction == "prev" and current_page > 1:
        current_page -= 1
    elif direction == "first":
        current_page = 1
    elif direction == "last":
        current_page = total_pages

    load_table_data(table_combobox.get(), page=current_page)

def fetch_columns_and_rows(table_name):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [column[1] for column in cursor.fetchall()]
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    connection.close()
    return columns, rows

def load_sql_data(page=1, page_size=20):
    global total_pages_sql, current_page_sql

    total_records = len(sql_rows)
    total_pages_sql = (total_records + page_size - 1) // page_size

    offset = (page - 1) * page_size
    page_rows = sql_rows[offset:offset + page_size]

    sql_tree.delete(*sql_tree.get_children())
    for row in page_rows:
        sql_tree.insert("", "end", values=row)

    pagination_label_sql.config(text=f"Página: {page} de {total_pages_sql}")

def change_page_sql(direction):
    global current_page_sql, total_pages_sql
    if direction == "next" and current_page_sql < total_pages_sql:
        current_page_sql += 1
    elif direction == "prev" and current_page_sql > 1:
        current_page_sql -= 1
    elif direction == "first":
        current_page_sql = 1
    elif direction == "last":
        current_page_sql = total_pages_sql

    load_sql_data(page=current_page_sql)

def execute_query_sql_frame():
    global sql_rows, sql_columns, current_page_sql
    query = query_text_sql.get("1.0", "end").strip()
    if not query:
        messagebox.showwarning("Aviso", "A consulta não pode estar vazia.")
        return
    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()
        cursor.execute(query)

        # Verifica se a query retorna resultados
        if cursor.description is not None:
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]

            sql_rows = rows
            sql_columns = columns
            current_page_sql = 1

            sql_tree.delete(*sql_tree.get_children())
            sql_tree["columns"] = columns
            # Ajuste para as colunas se adaptarem ao espaço disponível
            for col in columns:
                sql_tree.heading(col, text=col, anchor="w")
                sql_tree.column(col, anchor="w", width=150, stretch=True)

            load_sql_data(page=current_page_sql)
        else:
            # Não é um SELECT que retorna linhas
            connection.commit()
            messagebox.showinfo("Sucesso", "Consulta executada com sucesso.")
            sql_tree.delete(*sql_tree.get_children())
            sql_rows = []
            sql_columns = []
            pagination_label_sql.config(text="")

        query_history_list.append(query)
        query_history_sql.delete(0, "end")
        for q in query_history_list:
            query_history_sql.insert("end", q)

        connection.close()
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao executar a consulta: {e}")

def show_graph_frame():
    # Obter colunas e dados
    columns, data_rows = fetch_columns_and_rows("Musicas")
    
    if not data_rows or len(columns) < 2:
        messagebox.showwarning("Aviso", "Dados insuficientes para gerar um gráfico.")
        go_home()
        return

    # Filtrar colunas para X e Y
    x_columns = ["albumID", "categoria"]  # Colunas válidas para X
    y_columns = ["numero_faixa", "numero_visualizacoes"]  # Colunas válidas para Y
    
    # Manter apenas as colunas que existem na tabela
    x_columns = [col for col in columns if col in x_columns]
    y_columns = [col for col in columns if col in y_columns]

    # Verificar se há colunas válidas
    if not x_columns or not y_columns:
        messagebox.showwarning("Aviso", "Não há colunas válidas para gerar o gráfico.")
        go_home()
        return

    # Atualizar o frame de gráficos
    graph_frame.pack(fill="both", expand=True)
    for widget in graph_frame.winfo_children():
        widget.destroy()

    # Título
    ttk.Label(graph_frame, text="Configuração e Geração de Gráficos da Tabela 'Musicas'", font=("Helvetica", 16)).pack(pady=20)

    # Criar frame interno para os seletores
    selector_frame = ttk.Frame(graph_frame)
    selector_frame.pack(pady=10)

    # Combobox para Coluna X
    ttk.Label(selector_frame, text="Coluna X:").grid(row=0, column=0, padx=5)
    x_combobox = ttk.Combobox(selector_frame, values=x_columns, state="readonly", bootstyle="info")
    x_combobox.grid(row=0, column=1, padx=5)

    # Combobox para Coluna Y
    ttk.Label(selector_frame, text="Coluna Y:").grid(row=0, column=2, padx=5)
    y_combobox = ttk.Combobox(selector_frame, values=y_columns, state="readonly", bootstyle="info")
    y_combobox.grid(row=0, column=3, padx=5)

    # Tipo de Gráfico
    ttk.Label(selector_frame, text="Tipo de Gráfico:").grid(row=0, column=4, padx=5)
    graph_type_combobox = ttk.Combobox(selector_frame, values=["Barras", "Linhas", "Pizza"], state="readonly", bootstyle="info")
    graph_type_combobox.grid(row=0, column=5, padx=5)

    # Botões
    button_frame = ttk.Frame(graph_frame)
    button_frame.pack(pady=20)

    ttk.Button(button_frame, text="Gerar Gráfico", command=lambda: plot_graph(x_combobox.get(), y_combobox.get(), graph_type_combobox.get())).grid(row=0, column=0, padx=10)
    ttk.Button(button_frame, text="Voltar", command=go_home).grid(row=0, column=1, padx=10)

    # Forçar atualização da interface
    graph_frame.update_idletasks()


def plot_graph(x_column, y_column, graph_type):
    try:
        # Conectar ao banco de dados e buscar dados
        connection = sqlite3.connect(db_path)
        query = f"SELECT `{x_column}`, `{y_column}` FROM Musicas"
        data = pd.read_sql_query(query, connection)
        connection.close()

        # Garantir que os dados sejam tratados corretamente
        if data.empty:
            messagebox.showwarning("Aviso", "Sem dados disponíveis para gerar o gráfico.")
            return

        # Validar se Y é numérico
        if not pd.api.types.is_numeric_dtype(data[y_column]):
            messagebox.showwarning("Aviso", f"A coluna '{y_column}' deve conter valores numéricos.")
            return

        if not pd.api.types.is_numeric_dtype(data[x_column]):
            if y_column == "numero_visualizacoes":
                data_grouped = data.groupby(x_column)[y_column].sum()
            else:
                data_grouped = data.groupby(x_column).size()
        else:
            if x_column == "albumID" and y_column == "numero_faixa":
                data_grouped = data.groupby(x_column).size()
            elif y_column == "numero_visualizacoes":
                data_grouped = data.groupby(x_column)[y_column].sum()

        # Configurar a figura do gráfico
        fig = plt.Figure(figsize=(8, 5))
        ax = fig.add_subplot(111)

        # Gerar o gráfico com base no tipo selecionado
        if graph_type == "Barras":
            data_grouped.plot(kind="bar", ax=ax, color='#1f456f')
        elif graph_type == "Linhas":
            data_grouped.plot(kind="line", ax=ax, color='#016064')
        elif graph_type == "Pizza":
            if data_grouped.sum() <= 0:
                messagebox.showwarning("Aviso", "Os valores não são adequados para um gráfico de pizza.")
                return
            data_grouped.plot(kind="pie", autopct='%1.1f%%', ax=ax, ylabel='')  # Cores para o gráfico de pizza
        else:
            messagebox.showwarning("Aviso", "Tipo de gráfico inválido.")
            return

        # Criar uma nova janela para exibir o gráfico
        graph_window = ttk.Toplevel(root)
        graph_window.title(f"Gráfico de {graph_type} - {x_column} vs {y_column}")
        graph_window.geometry("800x600")  # Definir o tamanho da janela

        # Configurar os eixos e título
        ax.set_title(f"Gráfico de {graph_type} - {x_column} vs {y_column}")
        if graph_type != "Pizza":
            ax.set_xlabel(x_column)
            ax.set_ylabel("numero_faixa" if y_column != "numero_visualizacoes" and not pd.api.types.is_numeric_dtype(data[x_column]) else y_column)

        # Renderizar o gráfico no canvas
        canvas = FigureCanvasTkAgg(fig, master=graph_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)

    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao criar gráfico: {str(e)}")


def execute_search():
    search_term = search_text.get().strip()
    if not search_term:
        messagebox.showwarning("Aviso", "O campo de pesquisa não pode estar vazio.")
        return

    try:
        connection = sqlite3.connect(db_path)
        cursor = connection.cursor()

        query = """
        WITH MusicasFiltradas AS (
            SELECT DISTINCT Musicas.musicaID
            FROM Musicas
            LEFT JOIN Albuns ON Musicas.albumID = Albuns.albumID
            LEFT JOIN Contribuicoes ON Musicas.musicaID = Contribuicoes.musicaid
            LEFT JOIN Pessoas ON Contribuicoes.pessoaID = Pessoas.pessoaID
            WHERE Musicas.titulo LIKE ? 
            OR Albuns.titulo LIKE ?
            OR Pessoas.nome LIKE ?
        )
        SELECT 
            Musicas.titulo AS musica,
            Albuns.titulo AS album,
            GROUP_CONCAT(CASE WHEN Contribuicoes.funcao = 'Produtor' THEN Pessoas.nome END, ', ') AS produtores,
            GROUP_CONCAT(CASE WHEN Contribuicoes.funcao = 'Escritor' THEN Pessoas.nome END, ', ') AS escritores,
            GROUP_CONCAT(CASE WHEN Contribuicoes.funcao = 'Artista' THEN Pessoas.nome END, ', ') AS artistas
        FROM Musicas
        LEFT JOIN Albuns ON Musicas.albumID = Albuns.albumID
        LEFT JOIN Contribuicoes ON Musicas.musicaID = Contribuicoes.musicaid
        LEFT JOIN Pessoas ON Contribuicoes.pessoaID = Pessoas.pessoaID
        WHERE Musicas.musicaID IN (SELECT musicaID FROM MusicasFiltradas)
        GROUP BY Musicas.musicaID, Albuns.albumID;
        """

        wildcard = f"%{search_term}%"
        cursor.execute(query, (wildcard, wildcard, wildcard))
        rows = cursor.fetchall()

        columns = [desc[0] for desc in cursor.description]
        connection.close()

        # Limpar resultados anteriores
        search_tree.delete(*search_tree.get_children())
        search_tree["columns"] = columns

        for col in columns:
            search_tree.heading(col, text=col, anchor="w")
            search_tree.column(col, anchor="w", width=150)

        for row in rows:
            search_tree.insert("", "end", values=row)

    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao executar a pesquisa: {e}")

root = ttk.Window(themename="superhero")
root.title("Navegador de Base de Dados")
root.geometry("1800x900")

# Página inicial
home_frame = ttk.Frame(root)
home_frame.pack(fill="both", expand=True)

title_label = ttk.Label(home_frame, text="Discografia de Taylor Swift", font=("Helvetica", 24, "bold"), bootstyle="light")
title_label.pack(pady=20)

try:
    photo = PhotoImage(file="taylor_swift1.png")
    image_label = ttk.Label(home_frame, image=photo)
    image_label.photo = photo
    image_label.pack(pady=20)
except Exception as e:
    ttk.Label(home_frame, text="(Imagem não encontrada.)", font=("Helvetica", 10), bootstyle="danger").pack(pady=20)

button_frame = ttk.Frame(home_frame)
button_frame.pack(pady=20)

start_button = ttk.Button(button_frame, text="Visualizar Tabelas", command=lambda: [home_frame.pack_forget(), main_frame.pack(fill="both", expand=True)], bootstyle="primary")
start_button.pack(side="left", padx=10)

graph_button = ttk.Button(button_frame, text="Gráfico", command=lambda: [home_frame.pack_forget(), show_graph_frame()], bootstyle="success")
graph_button.pack(side="left", padx=10)

sql_button = ttk.Button(button_frame, text="SQL Query", command=lambda: [home_frame.pack_forget(), sql_frame.pack(fill="both", expand=True)], bootstyle="info")
sql_button.pack(side="left", padx=10)

pesquisar_button = ttk.Button(button_frame, text="Pesquisar", command=lambda: [home_frame.pack_forget(), search_frame.pack(fill="both", expand=True)], bootstyle="warning")
pesquisar_button.pack(side="left", padx=10)

# Frame principal (Visualizar Tabelas)
main_frame = ttk.Frame(root)
main_frame.pack_forget()

table_combobox = ttk.Combobox(main_frame, values=["Etiquetas", "Albuns", "Pessoas", "Musicas", "Associacoes", "Contribuicoes"], state="readonly", bootstyle="success")
table_combobox.pack(pady=5)
table_combobox.bind("<<ComboboxSelected>>", lambda e: [
    load_table_details(table_combobox.get()),
    load_table_data(table_combobox.get(), page=1)
])

details_text = ttk.Text(main_frame, height=10, font=("Courier", 12))
details_text.pack(pady=5, fill="x")

table_tree = ttk.Treeview(main_frame, show="headings", bootstyle="info")
table_tree.pack(pady=10, fill="both", expand=True)

pagination_label = ttk.Label(main_frame, text="Página: 1", bootstyle="info")
pagination_label.pack(side="bottom", padx=5)

pagination_frame = ttk.Frame(main_frame)
pagination_frame.pack(pady=10)

first_button = ttk.Button(pagination_frame, text="Primeira Página", command=lambda: change_page("first"), bootstyle="secondary")
first_button.pack(side="left", padx=10)

prev_button = ttk.Button(pagination_frame, text="Recuar", command=lambda: change_page("prev"), bootstyle="warning")
prev_button.pack(side="left", padx=10)

next_button = ttk.Button(pagination_frame, text="Avançar", command=lambda: change_page("next"), bootstyle="success")
next_button.pack(side="left", padx=10)

last_button = ttk.Button(pagination_frame, text="Última Página", command=lambda: change_page("last"), bootstyle="secondary")
last_button.pack(side="left", padx=10)

ttk.Button(main_frame, text="Voltar", command=go_home, bootstyle="secondary").pack(pady=5)

# Frame de gráfico
graph_frame = ttk.Frame(root)
graph_frame.pack_forget()

# Frame de Pesquisa
search_frame = ttk.Frame(root)
search_frame.pack_forget()

ttk.Label(search_frame, text="Pesquisar por nome da música, álbum, produtor, escritor ou artista:", font=("Helvetica", 14)).pack(pady=10)
search_text = ttk.Entry(search_frame, bootstyle="info")
search_text.pack(pady=5, fill="x")
search_button = ttk.Button(search_frame, text="Pesquisar", command=execute_search, bootstyle="primary")
search_button.pack(pady=5)

search_tree = ttk.Treeview(search_frame, show="headings", bootstyle="info")
search_tree.pack(pady=10, fill="both", expand=True)
ttk.Button(search_frame, text="Voltar", command=go_home, bootstyle="secondary").pack(pady=20)

# Frame de SQL
sql_frame = ttk.Frame(root)
sql_frame.pack_forget()

ttk.Label(sql_frame, text="Executar Query SQL:", font=("Helvetica", 16, "bold")).pack(pady=10)

query_text_sql = ttk.Text(sql_frame, height=5, font=("Courier", 12))
query_text_sql.pack(pady=5, fill="x")

execute_query_button = ttk.Button(sql_frame, text="Executar Consulta", command=execute_query_sql_frame, bootstyle="primary")
execute_query_button.pack(pady=5)

sql_tree = ttk.Treeview(sql_frame, show="headings", bootstyle="info")
sql_tree.pack(pady=10, fill="both", expand=True)

pagination_label_sql = ttk.Label(sql_frame, text="", bootstyle="info")
pagination_label_sql.pack(side="bottom", padx=5)

pagination_sql_frame = ttk.Frame(sql_frame)
pagination_sql_frame.pack(pady=10)

first_button_sql = ttk.Button(pagination_sql_frame, text="Primeira Página", command=lambda: change_page_sql("first"), bootstyle="secondary")
first_button_sql.pack(side="left", padx=10)

prev_button_sql = ttk.Button(pagination_sql_frame, text="Recuar", command=lambda: change_page_sql("prev"), bootstyle="warning")
prev_button_sql.pack(side="left", padx=10)

next_button_sql = ttk.Button(pagination_sql_frame, text="Avançar", command=lambda: change_page_sql("next"), bootstyle="success")
next_button_sql.pack(side="left", padx=10)

last_button_sql = ttk.Button(pagination_sql_frame, text="Última Página", command=lambda: change_page_sql("last"), bootstyle="secondary")
last_button_sql.pack(side="left", padx=10)

ttk.Label(sql_frame, text="Histórico de Consultas:", font=("Helvetica", 14)).pack(pady=10)
query_history_sql = Listbox(sql_frame, height=5)
query_history_sql.pack(pady=5, fill="x")

queries_pre_feitas_button = ttk.Button(sql_frame, text="Queries Pré-Feitas", command=go_to_pre_made_queries, bootstyle="primary")
queries_pre_feitas_button.pack(pady=5)

ttk.Button(sql_frame, text="Voltar", command=go_home, bootstyle="secondary").pack(pady=20)

# Frame para Queries Pré-Feitas
pre_made_queries_frame = ttk.Frame(root)
pre_made_queries_frame.pack_forget()

ttk.Label(pre_made_queries_frame, text="Página de Queries Pré-Feitas", font=("Helvetica", 22)).pack(pady=(20,10))

difficulty_label = ttk.Label(pre_made_queries_frame, text="Dificuldade Selecionada:", font=("Helvetica", 18))
difficulty_label.pack(pady=(5,0))

objective_label = ttk.Label(pre_made_queries_frame, text="Objetivo:", font=("Helvetica", 18))
objective_label.pack(pady=(0,10))

ttk.Button(pre_made_queries_frame, text="Voltar", command=go_back_to_sql, bootstyle="secondary").pack(pady=(0,10))

queries_by_diff = {"Fácil": [], "Médio": [], "Difícil": []}
for i, q in enumerate(pre_made_queries):
    queries_by_diff[q["dificuldade"]].append((i, q))

difficulties_container = ttk.Frame(pre_made_queries_frame)
difficulties_container.pack(fill="both", expand=True, padx=20, pady=20)

difficulties_container.grid_columnconfigure(0, weight=1, uniform="col", minsize=300)
difficulties_container.grid_columnconfigure(1, weight=1, uniform="col", minsize=300)
difficulties_container.grid_columnconfigure(2, weight=1, uniform="col", minsize=300)

facil_frame = ttk.Labelframe(difficulties_container, text="Fácil", bootstyle="info")
facil_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

medio_frame = ttk.Labelframe(difficulties_container, text="Médio", bootstyle="warning")
medio_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

dificil_frame = ttk.Labelframe(difficulties_container, text="Difícil", bootstyle="danger")
dificil_frame.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)

def load_execute_and_return(index):
    load_pre_made_query(index)
    go_back_to_sql()
    execute_query_sql_frame()

def create_queries_layout(parent_frame, queries_list):
    for idx, q in queries_list:
        query_frame = ttk.Frame(parent_frame)
        query_frame.pack(fill="x", pady=15, padx=10)

        query_label = ttk.Label(
            query_frame,
            text=q["objetivo"],
            wraplength=260,
            justify="center",
            anchor="center",
        )
        query_label.pack(fill="x", padx=20, pady=5)

        query_button = ttk.Button(query_frame, text="Executar", command=lambda i=idx: load_execute_and_return(i), bootstyle="info")
        query_button.pack(pady=5)

create_queries_layout(facil_frame, queries_by_diff["Fácil"])
create_queries_layout(medio_frame, queries_by_diff["Médio"])
create_queries_layout(dificil_frame, queries_by_diff["Difícil"])

root.mainloop()
