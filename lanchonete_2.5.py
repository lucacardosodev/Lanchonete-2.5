
import customtkinter as ctk
import sqlite3
import os
from tkinter import messagebox

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


# --- Banco de dados ---
def conectar():
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sistema1.db")
    conexao = sqlite3.connect(caminho)
    cursor = conexao.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS produtos (
        nome TEXT PRIMARY KEY, preco REAL, quantidade INTEGER)""")
    conexao.commit()
    return conexao, cursor


def obter_nomes_produtos():
    conexao, cursor = conectar()
    cursor.execute("SELECT nome FROM produtos ORDER BY nome")
    produtos = [linha[0] for linha in cursor.fetchall()]
    conexao.close()
    return produtos

 #função do botão de limpar campos
def limpar_campos():
    entry_nome.delete(0, "end")
    entry_preco.delete(0, "end")
    entry_quantidade.delete(0, "end")


# --- Sistema principal ---
def abrir_sistema_principal():
    global janela, caixa_resultados, entry_nome, entry_preco, entry_quantidade
    janela_login.destroy()
    janela = ctk.CTk()
    janela.title("Lanchonete Ennius Muniz")
    janela.geometry("500x750")

    ctk.CTkLabel(janela, text="Cadastro de Produtos", font=("Arial", 20, "bold")).pack(pady=15)
    entry_nome = ctk.CTkEntry(janela, placeholder_text="Nome do Produto", width=350)
    entry_nome.pack(pady=8)

    entry_preco = ctk.CTkEntry(janela, placeholder_text="Preço (Ex: 12.50)", width=350)
    entry_preco.pack(pady=8)

    entry_quantidade = ctk.CTkEntry(janela, placeholder_text="Quantidade em Estoque", width=350)
    entry_quantidade.pack(pady=8)

    frame_botoes = ctk.CTkFrame(janela)
    frame_botoes.pack(pady=8)

    ctk.CTkButton(frame_botoes, text="Salvar Produto", command=cadastrar_produto,
                  fg_color="darkblue", hover_color="navy", width=150).pack(side="left", padx=5)
    ctk.CTkButton(frame_botoes, text="Limpar Campos", command=limpar_campos,
                  width=150).pack(side="left", padx=5)

    ctk.CTkButton(janela, text="Editar Estoque", command=abrir_janela_atualizar_estoque,
                  fg_color="purple", hover_color="purple").pack(pady=8)
    ctk.CTkButton(janela, text="Consultar Produtos", command=consultar_produtos,
                  fg_color="orange", hover_color="darkorange").pack(pady=8)
    ctk.CTkButton(janela, text="Vender", command=abrir_janela_venda,
                  fg_color="green", hover_color="darkgreen").pack(pady=8)

    caixa_resultados = ctk.CTkTextbox(janela, width=400, height=150, text_color="white")
    caixa_resultados.pack(pady=15)
    caixa_resultados.tag_config("perigo", foreground="red")
    caixa_resultados.configure(state="disabled")

    ctk.CTkButton(janela, text="Encerrar Sistema", command=encerrar_sistema,
                  fg_color="red", hover_color="darkred").pack(pady=10)

    consultar_produtos()
    janela.mainloop()


# --- Consultar produtos ---
def consultar_produtos():
    conexao, cursor = conectar()
    cursor.execute("SELECT nome, preco, quantidade FROM produtos ORDER BY nome")
    itens = cursor.fetchall()
    conexao.close()

    caixa_resultados.configure(state="normal")
    caixa_resultados.delete("1.0", "end")
    
    if not itens:
        caixa_resultados.insert("end", "Nenhum produto cadastrado.\n")

    for nome, preco, quantidade in itens:
        texto = f"Produto: {nome} | Preço: R${preco:.2f} | Estoque: {quantidade}\n"
        caixa_resultados.insert("end", texto, "perigo" if quantidade <= 5 else "normal")

    caixa_resultados.configure(state="disabled")


# --- Cadastrar produto ---zz
def cadastrar_produto():
    nome = entry_nome.get().strip()
    preco_str = entry_preco.get().strip().replace(",", ".")
    quantidade_str = entry_quantidade.get().strip()

    if not nome or not preco_str or not quantidade_str:
        messagebox.showwarning("Aviso", "Preencha o nome, o preço e a quantidade.")
        return

    try:
        preco, quantidade = float(preco_str), int(quantidade_str)
        if preco < 0 or quantidade < 0:
            messagebox.showwarning("Aviso", "Os valores não podem ser negativos!")
            return
    except ValueError:
        messagebox.showerror("Erro", "Digite um preço válido e uma quantidade inteira.")
        return

    conexao, cursor = conectar()
    try:
        cursor.execute("INSERT INTO produtos VALUES (?, ?, ?)", (nome, preco, quantidade))
        conexao.commit()
    except sqlite3.IntegrityError:
        messagebox.showwarning("Aviso", "Este produto já está cadastrado!")
        return
    finally:
        conexao.close()

    messagebox.showinfo("Sucesso", f"Produto '{nome}' cadastrado!")
    limpar_campos()
    consultar_produtos()


# --- Atualizar estoque ---
def abrir_janela_atualizar_estoque():
    produtos = obter_nomes_produtos()
    if not produtos:
        messagebox.showwarning("Estoque vazio", "Cadastre um produto antes de atualizar.")
        return

    dialog = ctk.CTkToplevel(janela)
    dialog.title("Atualizar Estoque")
    dialog.geometry("350x280")
    dialog.resizable(False, False)
    dialog.attributes("-topmost", True)
    dialog.grab_set()

    ctk.CTkLabel(dialog, text="Editar Estoque", font=("Arial", 18, "bold")).pack(pady=15)
    ctk.CTkLabel(dialog, text="Selecione o produto:").pack()
    combo = ctk.CTkOptionMenu(dialog, values=produtos, width=220)
    combo.pack(pady=5)
    ctk.CTkLabel(dialog, text="Nova quantidade em estoque:").pack(pady=(10, 3))
    entry_qtd = ctk.CTkEntry(dialog, placeholder_text="Digite a quantidade", width=220)
    entry_qtd.pack(pady=5)

    def salvar():
        nome, valor = combo.get(), entry_qtd.get().strip()
        if not valor:
            messagebox.showwarning("Aviso", "Digite a nova quantidade.", parent=dialog)
            return
        try:
            quantidade = int(valor)
            if quantidade < 0:
                messagebox.showwarning("Aviso", "A quantidade não pode ser negativa.", parent=dialog)
                return
        except ValueError:
            messagebox.showerror("Erro", "Digite uma quantidade inteira válida.", parent=dialog)
            return

        conexao, cursor = conectar()
        cursor.execute("UPDATE produtos SET quantidade = ? WHERE nome = ?", (quantidade, nome))
        conexao.commit()
        atualizado = cursor.rowcount
        conexao.close()

        if atualizado == 0:
            messagebox.showerror("Erro", "Não foi possível atualizar o produto.", parent=dialog)
            return

        messagebox.showinfo("Sucesso", f"Estoque de '{nome}' atualizado para {quantidade} unidades.", parent=dialog)
        consultar_produtos()
        dialog.destroy()

    ctk.CTkButton(dialog, text="Salvar Estoque", command=salvar,
                  fg_color="darkblue", hover_color="navy").pack(pady=15)


# --- Vender produto ---
def abrir_janela_venda():
    produtos = obter_nomes_produtos()
    if not produtos:
        messagebox.showwarning("Sem produtos", "Cadastre um produto antes de realizar uma venda.")
        return
    # Instancia a nova janela sobre a interface principal 
    dialog = ctk.CTkToplevel(janela)

    dialog.title("Vender Produto")
    dialog.geometry("350x300")
    
    dialog.resizable(False, False)

    #topmost coloca a janela criada na frente das outras janelas
    dialog.attributes("-topmost", True)
    # grab bloqueia o uso de outras janelas deixando apenas a utilizada no momento 
    dialog.grab_set()

    ctk.CTkLabel(dialog, text="Registrar Venda", font=("Arial", 18, "bold")).pack(pady=15)
    ctk.CTkLabel(dialog, text="Selecione o produto:").pack()
    combo = ctk.CTkOptionMenu(dialog, values=produtos, width=220)
    combo.pack(pady=5)
    ctk.CTkLabel(dialog, text="Quantidade a vender:").pack(pady=(10, 3))
    entry_qtd = ctk.CTkEntry(dialog, placeholder_text="Digite a quantidade", width=220)
    entry_qtd.pack(pady=5)

    def confirmar():
        nome, valor = combo.get(), entry_qtd.get().strip()
        if not valor:
            messagebox.showwarning("Aviso", "Digite a quantidade que deseja vender.", parent=dialog)
            return
        try:
            quantidade = int(valor)
            if quantidade <= 0:
                messagebox.showwarning("Aviso", "A quantidade deve ser maior que zero.", parent=dialog)
                return
        except ValueError:
            messagebox.showerror("Erro", "Digite uma quantidade inteira válida.", parent=dialog)
            return

        conexao, cursor = conectar()
        cursor.execute("SELECT quantidade, preco FROM produtos WHERE nome = ?", (nome,))
        resultado = cursor.fetchone()

        if resultado is None:
            conexao.close()
            messagebox.showerror("Erro", "Produto não encontrado.", parent=dialog)
            return

        estoque, preco = resultado
        if quantidade > estoque:
            conexao.close()
            messagebox.showwarning("Estoque insuficiente",
                f"Produto: {nome}\nEstoque disponível: {estoque}\nQuantidade solicitada: {quantidade}",
                parent=dialog)
            return

        cursor.execute("""UPDATE produtos SET quantidade = quantidade - ?
                          WHERE nome = ? AND quantidade >= ?""", (quantidade, nome, quantidade))

        if cursor.rowcount == 0:
            conexao.rollback()
            conexao.close()
            messagebox.showwarning("Estoque insuficiente", "Não há unidades suficientes.", parent=dialog)
            return

        conexao.commit()
        conexao.close()
        total = preco * quantidade
        messagebox.showinfo("Venda realizada",
            f"Produto: {nome}\nQuantidade vendida: {quantidade}\n"
            f"Valor total: R${total:.2f}\nEstoque restante: {estoque - quantidade}",
            parent=dialog)
        consultar_produtos()
        dialog.destroy()

    ctk.CTkButton(dialog, text="Confirmar Venda", command=confirmar,
                  fg_color="green", hover_color="darkgreen").pack(pady=15)


# --- Encerrar e login ---
def encerrar_sistema():
    messagebox.showinfo("Encerrando", "O sistema será encerrado.")
    janela.destroy()


def validar_login():
    if entry_user.get() == "admin" and entry_senha.get() == "123":
        abrir_sistema_principal()
    else:
        messagebox.showerror("Erro de autenticação", "Credenciais inválidas.")


janela_login = ctk.CTk()
janela_login.title("Acesso")
janela_login.geometry("300x350")

ctk.CTkLabel(janela_login, text="Acesso ao Sistema",
             font=("Arial", 16, "bold")).pack(pady=20)
entry_user = ctk.CTkEntry(janela_login, placeholder_text="Usuário")
entry_user.pack(pady=10)
entry_senha = ctk.CTkEntry(janela_login, placeholder_text="Senha", show="*")
entry_senha.pack(pady=10)
ctk.CTkButton(janela_login, text="Autenticar", command=validar_login).pack(pady=30)

janela_login.mainloop()
