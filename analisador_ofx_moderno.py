# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from datetime import datetime
import re
import os
import sv_ttk  # Importa a biblioteca para o tema moderno

class OFXAnalyzerApp(tk.Tk):
    """
    Uma aplicação de desktop com visual moderno para analisar extratos bancários OFX.
    """
    def __init__(self):
        super().__init__()
        self.title("Analisador de Extrato OFX 📄")
        self.geometry("1024x768")

        # --- Aplica o tema moderno ---
        sv_ttk.set_theme("light")

        # --- Define fontes e cores ---
        self.font_normal = ("Segoe UI", 10)
        self.font_bold = ("Segoe UI", 11, "bold")
        self.font_header = ("Segoe UI", 14, "bold")
        self.color_credit = "#2E8B57"  # Verde Mar
        self.color_debit = "#B22222"   # Vermelho Tijolo
        self.color_balance = "#000080" # Azul Marinho

        self._create_widgets()

    def _create_widgets(self):
        """Cria e organiza todos os widgets na janela principal."""
        
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill="both", expand=True)

        # --- Botão Superior ---
        load_button = ttk.Button(main_frame, text="Selecionar Arquivo OFX", command=self.load_file, style='Accent.TButton')
        load_button.pack(pady=(0, 20))
        
        # --- Frame de Informações da Conta (Grid Layout) ---
        info_frame = ttk.LabelFrame(main_frame, text="Dados da Conta", padding=15)
        info_frame.pack(fill="x", pady=10)
        
        self.info_labels = {}
        fields = ["Arquivo", "Banco", "Agência", "Conta", "Período"]
        for i, field in enumerate(fields):
            label = ttk.Label(info_frame, text=f"{field}:", font=self.font_normal)
            label.grid(row=i, column=0, sticky="w", padx=5, pady=2)
            value_label = ttk.Label(info_frame, text="N/A", font=self.font_bold)
            value_label.grid(row=i, column=1, sticky="w", padx=5, pady=2)
            self.info_labels[field] = value_label

        # --- Frame das Transações ---
        tree_frame = ttk.LabelFrame(main_frame, text="Transações do Período", padding=15)
        tree_frame.pack(fill="both", expand=True, pady=10)
        
        self.tree = ttk.Treeview(tree_frame, columns=('Data', 'Descrição', 'Valor', 'Tipo'), show='headings')
        self.tree.heading('Data', text='Data')
        self.tree.heading('Descrição', text='Descrição')
        self.tree.heading('Valor', text='Valor (R$)')
        self.tree.heading('Tipo', text='Tipo')
        
        self.tree.column('Data', width=100, anchor='center')
        self.tree.column('Descrição', width=450)
        self.tree.column('Valor', width=150, anchor='e')
        self.tree.column('Tipo', width=100, anchor='center')

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.tag_configure('credit', foreground=self.color_credit)
        self.tree.tag_configure('debit', foreground=self.color_debit)

        # --- Frame do Resumo Financeiro (Grid Layout) ---
        summary_frame = ttk.LabelFrame(main_frame, text="Resumo Financeiro 📊", padding=20)
        summary_frame.pack(fill="x", pady=10)
        summary_frame.columnconfigure((0, 1, 2), weight=1) # Faz as colunas se expandirem igualmente

        # Títulos
        ttk.Label(summary_frame, text="Total de Créditos", font=self.font_normal, anchor="center").grid(row=0, column=0)
        ttk.Label(summary_frame, text="Total de Débitos", font=self.font_normal, anchor="center").grid(row=0, column=1)
        ttk.Label(summary_frame, text="Saldo do Período", font=self.font_normal, anchor="center").grid(row=0, column=2)

        # Valores
        self.summary_credit = ttk.Label(summary_frame, text="R$ 0,00", font=self.font_header, foreground=self.color_credit, anchor="center")
        self.summary_credit.grid(row=1, column=0)
        self.summary_debit = ttk.Label(summary_frame, text="R$ 0,00", font=self.font_header, foreground=self.color_debit, anchor="center")
        self.summary_debit.grid(row=1, column=1)
        self.summary_balance = ttk.Label(summary_frame, text="R$ 0,00", font=self.font_header, foreground=self.color_balance, anchor="center")
        self.summary_balance.grid(row=1, column=2)

    def load_file(self):
        filepath = filedialog.askopenfilename(title="Selecione o arquivo OFX", filetypes=(("Arquivos OFX", "*.ofx"), ("Todos os arquivos", "*.*")))
        if not filepath:
            return
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            self.parse_and_display(content, os.path.basename(filepath))
        except Exception as e:
            messagebox.showerror("Erro de Leitura", f"Não foi possível ler o arquivo.\n\nErro: {e}")

    def parse_and_display(self, content, filename):
        # Limpa dados anteriores
        self.tree.delete(*self.tree.get_children())
        for label in self.info_labels.values():
            label.config(text="N/A")
        
        # --- Parse e exibe informações da conta ---
        org = self._find_tag(content, "ORG") or "Não encontrado"
        agencia = self._find_tag(content, "BRANCHID") or "Não encontrada"
        conta = self._find_tag(content, "ACCTID") or "Não encontrada"
        dt_start = self._format_date(self._find_tag(content, "DTSTART"))
        dt_end = self._format_date(self._find_tag(content, "DTEND"))
        periodo = f"{dt_start} a {dt_end}" if dt_start and dt_end else "Não encontrado"

        self.info_labels["Arquivo"].config(text=filename)
        self.info_labels["Banco"].config(text=org)
        self.info_labels["Agência"].config(text=agencia)
        self.info_labels["Conta"].config(text=conta)
        self.info_labels["Período"].config(text=periodo)

        # --- Parse e exibe transações ---
        total_credit, total_debit = 0.0, 0.0
        tran_list_match = re.search(r"<BANKTRANLIST>(.*?)</BANKTRANLIST>", content, re.DOTALL)
        if not tran_list_match:
            messagebox.showwarning("Aviso", "Nenhuma lista de transações (<BANKTRANLIST>) encontrada.")
            return

        transactions = re.findall(r"<STMTTRN>(.*?)</STMTTRN>", tran_list_match.group(1), re.DOTALL)
        for trans_text in transactions:
            trntype = self._find_tag(trans_text, "TRNTYPE")
            dtposted = self._find_tag(trans_text, "DTPOSTED")
            trnamt = self._find_tag(trans_text, "TRNAMT")
            memo = self._find_tag(trans_text, "MEMO")
            
            amount = float(trnamt)
            
            if trntype == 'CREDIT':
                total_credit += amount
                tags, type_label = ('credit',), 'Crédito'
            else:
                total_debit += amount
                tags, type_label = ('debit',), 'Débito'
            
            self.tree.insert('', 'end', values=(self._format_date(dtposted), self._translate_memo(memo), self._format_currency(amount), type_label), tags=tags)

        # --- Atualiza o Resumo ---
        balance = total_credit + total_debit
        self.summary_credit.config(text=self._format_currency(total_credit))
        self.summary_debit.config(text=self._format_currency(total_debit))
        self.summary_balance.config(text=self._format_currency(balance))

    def _find_tag(self, content, tag_name):
        match = re.search(f"<{tag_name}>(.*?)(?:\r?\n|</{tag_name}>)", content)
        return match.group(1).strip() if match else None

    def _format_date(self, date_str):
        if not date_str: return None
        try:
            return datetime.strptime(date_str[:8], '%Y%m%d').strftime('%d/%m/%Y')
        except (ValueError, TypeError):
            return "N/A"

    def _format_currency(self, amount):
        if amount is None: return "R$ 0,00"
        return f"R$ {amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def _translate_memo(self, memo):
        if not memo: return "Descrição não informada"
        translations = {
            "DEP DIN CX AG": "Depósito em Dinheiro na Agência", "TED AUTO ATEND": "TED via Autoatendimento",
            "TAR PIX EXTE EMISSAO": "Tarifa PIX Externo - Emissão", "SMS BANPARA": "Tarifa SMS Banpará",
            "PACOTE TARIFA PJ": "Pacote de Tarifas Pessoa Jurídica", "TRANSF ELET TED": "Transferência Eletrônica - TED",
            "TED PESSOAL": "Tarifa TED", "PAGTO PIX EXTERNO": "Pagamento PIX Externo",
            "PAGTO TITULO CAIXA": "Pagamento de Título - Caixa"
        }
        return translations.get(memo.strip(), memo.strip())

if __name__ == "__main__":
    app = OFXAnalyzerApp()
    app.mainloop()