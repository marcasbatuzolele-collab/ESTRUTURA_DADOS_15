import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3

from datetime import datetime
# Sem dependências externas além da biblioteca padrão


class HashTable:
    """Implementação de Hash Table para gestão de estudantes"""
    
    def __init__(self, size=100):
        self.size = size
        self.table = [[] for _ in range(size)]
    
    def hash_function(self, key):
        """Função hash usando módulo"""
        hash_value = 0
        for char in str(key):
            hash_value = (hash_value * 31 + ord(char)) % self.size
        return hash_value
    
    def insert(self, key, value):
        """Inserir elemento - O(1) tempo médio"""
        index = self.hash_function(key)
        for i, (k, v) in enumerate(self.table[index]):
            if k == key:
                self.table[index][i] = (key, value)
                return
        self.table[index].append((key, value))
    
    def search(self, key):
        """Buscar elemento - O(1) tempo médio"""
        index = self.hash_function(key)
        for k, v in self.table[index]:
            if k == key:
                return v
        return None
    
    def delete(self, key):
        """Remover elemento - O(1) tempo médio"""
        index = self.hash_function(key)
        for i, (k, v) in enumerate(self.table[index]):
            if k == key:
                del self.table[index][i]
                return True
        return False


class Tooltip:
    """Classe simples para tooltips em widgets Tkinter."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, _event=None):
        if self.tipwindow:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                         background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                         font=("Arial", 9))
        label.pack(ipadx=4, ipady=2)

    def hide(self, _event=None):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class CourseGraph:
    """Grafo dirigido para representar disciplinas e pré-requisitos."""

    def __init__(self):
        # Representação por lista de adjacência: {disciplina: [pré-requisitos]}
        self.graph = {}
    
    def add_vertex(self, course_id):
        """Adicionar vértice (disciplina)"""
        if course_id not in self.graph:
            self.graph[course_id] = []
    
    def add_edge(self, from_course, to_course):
        """Adicionar aresta (pré-requisito)"""
        if from_course not in self.graph:
            self.graph[from_course] = []
        if to_course not in self.graph[from_course]:
            self.graph[from_course].append(to_course)
    
    def get_prerequisites(self, course_id):
        """Obter todos os pré-requisitos usando DFS"""
        if course_id not in self.graph:
            return []
        
        visited = set()
        prereqs = []
        
        def dfs(node):
            if node in visited:
                return
            visited.add(node)
            if node in self.graph:
                for prereq in self.graph[node]:
                    prereqs.append(prereq)
                    dfs(prereq)
        
        dfs(course_id)
        return list(set(prereqs))
    
    def has_cycle(self):
        """Verificar se há ciclos no grafo (DFS)"""
        visited = set()
        rec_stack = set()
        
        def dfs(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in self.graph.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for node in self.graph:
            if node not in visited:
                if dfs(node):
                    return True
        return False


class AcademicSystemDB:
    """Gestão da base de dados SQLite"""
    
    def __init__(self, db_name="academic_system.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()
        self.init_sample_data()
    
    def create_tables(self):
        """Criar tabelas no banco de dados"""
        cursor = self.conn.cursor()
        
        # Tabela de estudantes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                hash_index INTEGER,
                created_at TEXT
            )
        ''')
        
        # Tabela de disciplinas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT
            )
        ''')
        
        # Tabela de pré-requisitos (arestas do grafo)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prerequisites (
                course_id TEXT,
                prerequisite_id TEXT,
                FOREIGN KEY (course_id) REFERENCES courses(id),
                FOREIGN KEY (prerequisite_id) REFERENCES courses(id),
                PRIMARY KEY (course_id, prerequisite_id)
            )
        ''')
        
        # Tabela de inscrições
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                student_id TEXT,
                course_id TEXT,
                enrolled_at TEXT,
                FOREIGN KEY (student_id) REFERENCES students(id),
                FOREIGN KEY (course_id) REFERENCES courses(id),
                PRIMARY KEY (student_id, course_id)
            )
        ''')
        
        self.conn.commit()
    
    def init_sample_data(self):
        """Inicializar dados de exemplo"""
        cursor = self.conn.cursor()
        
        # Verificar se já existem dados
        cursor.execute("SELECT COUNT(*) FROM students")
        if cursor.fetchone()[0] > 0:
            return
        
        # Dados de exemplo - membros do grupo
        students = [
            ('2024001', 'Afonso Ricardo', 'afonso@ukv.ao'),
            ('2024002', 'Augusto Caleb Miguel Domingos', 'augusto@ukv.ao'),
            ('2024003', 'Batuzolele Eduardo', 'batuzolele@ukv.ao'),
            ('2024004', 'Gabriel Nsuca Divela Ndombele', 'gabriel@ukv.ao'),
            ('2024005', 'João Bosco Kiala Miguel', 'joao@ukv.ao'),
            ('2024006', 'Luís Álvaro Samuel Adolfo', 'luis@ukv.ao'),
            ('2024007', 'Nsambu David Miguel', 'nsambu@ukv.ao')
        ]
        
        hash_table = HashTable()
        for student_id, name, email in students:
            hash_index = hash_table.hash_function(student_id)
            cursor.execute(
                "INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                (student_id, name, email, hash_index, datetime.now().isoformat())
            )
        
        # Disciplinas de exemplo
        courses = [
            ('ED1', 'Estrutura de Dados I'),
            ('ED2', 'Estrutura de Dados II'),
            ('ALG1', 'Algoritmos I'),
            ('ALG2', 'Algoritmos II'),
            ('BD', 'Base de Dados'),
            ('RC', 'Redes de Computadores'),
            ('SO', 'Sistemas Operativos')
        ]
        
        for course_id, name in courses:
            cursor.execute(
                "INSERT INTO courses VALUES (?, ?, ?)",
                (course_id, name, datetime.now().isoformat())
            )
        
        # Pré-requisitos (arestas do grafo)
        prerequisites = [
            ('ED2', 'ED1'),
            ('ALG1', 'ED1'),
            ('ALG2', 'ED2'),
            ('ALG2', 'ALG1'),
            ('BD', 'ED2'),
            ('RC', 'ED1'),
            ('SO', 'ED1')
        ]
        
        for course_id, prereq_id in prerequisites:
            cursor.execute(
                "INSERT INTO prerequisites VALUES (?, ?)",
                (course_id, prereq_id)
            )
        
        self.conn.commit()
    
    def close(self):
        """Fechar conexão com banco de dados"""
        self.conn.close()


class AcademicSystemGUI:
    """Interface gráfica do sistema"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestão Académica - Hash Tables + Grafos")
        self.root.geometry("1400x800")
        self.root.configure(bg='#f0f0f0')
        # Estilo e fontes
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        self.default_font = ('Segoe UI', 10)
        self.header_font = ('Segoe UI', 20, 'bold')
        self.root.option_add("*Font", self.default_font)
        
        # Inicializar estruturas de dados
        self.db = AcademicSystemDB()
        self.hash_table = HashTable()
        self.course_graph = CourseGraph()
        
        # Carregar dados do banco
        self.load_data()
        
        # Criar interface
        self.create_header()
        self.create_notebook()

        # Barra de estado inferior
        status_frame = tk.Frame(self.root, bg='#eceff1', height=26)
        status_frame.pack(fill='x', side='bottom')
        self.status_label = tk.Label(status_frame, text='Pronto', anchor='w', bg='#eceff1')
        self.status_label.pack(fill='x', padx=10)

        self.set_status('Pronto')
        
        # Protocolo de fechamento
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_header(self):
        """Criar cabeçalho"""
        header_frame = tk.Frame(self.root, bg='#1e88e5', height=120)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)

        # Logo simples à esquerda
        logo = tk.Canvas(header_frame, width=120, height=80, bg='#1e88e5', highlightthickness=0)
        logo.create_oval(10, 10, 70, 70, fill='#ffffff', outline='')
        logo.create_text(40, 40, text='HG', fill='#1e88e5', font=('Segoe UI', 18, 'bold'))
        logo.pack(side='left', padx=20, pady=15)

        text_frame = tk.Frame(header_frame, bg='#1e88e5')
        text_frame.pack(side='left', fill='y', pady=10)

        title = tk.Label(
            text_frame,
            text="Sistema de Gestão Académica",
            font=self.header_font,
            bg='#1e88e5',
            fg='white'
        )
        title.pack(anchor='w')

        subtitle = tk.Label(
            text_frame,
            text="Hash Tables • Grafos Direcionados | Python + Tkinter + SQLite",
            font=(self.default_font[0], 10),
            bg='#1e88e5',
            fg='#e3f2fd'
        )
        subtitle.pack(anchor='w')

        reference = tk.Label(
            text_frame,
            text='Baseado em: Gagniuc & Toderici (2025)',
            font=(self.default_font[0], 9, 'italic'),
            bg='#1e88e5',
            fg='#e3f2fd'
        )
        reference.pack(anchor='w', pady=4)

        # Aplicar sombra/espacamento visual
        header_frame.update()

    def set_status(self, text):
        try:
            self.status_label.config(text=text)
            self.root.update_idletasks()
        except Exception:
            pass
    
    def create_notebook(self):
        """Criar abas do sistema"""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba de estudantes
        self.students_frame = ttk.Frame(notebook)
        notebook.add(self.students_frame, text='📚 Estudantes (Hash Table)')
        self.create_students_tab()
        
        # Aba de disciplinas
        self.courses_frame = ttk.Frame(notebook)
        notebook.add(self.courses_frame, text='📖 Disciplinas (Grafo)')
        self.create_courses_tab()
        
        # Aba de inscrições
        self.enrollments_frame = ttk.Frame(notebook)
        notebook.add(self.enrollments_frame, text='✏️ Inscrições')
        self.create_enrollments_tab()
        
        # Aba de análise
        self.analysis_frame = ttk.Frame(notebook)
        notebook.add(self.analysis_frame, text='📊 Análise de Complexidade')
        self.create_analysis_tab()
    
    def create_students_tab(self):
        """Criar aba de estudantes"""
        # Frame de busca
        search_frame = tk.Frame(self.students_frame, bg='white', pady=10)
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(
            search_frame,
            text="Buscar Estudante (O(1)):",
            font=('Arial', 11, 'bold'),
            bg='white'
        ).pack(side='left', padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_students)
        
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=('Arial', 11),
            width=40
        )
        search_entry.pack(side='left', padx=5)
        # Placeholder amigável
        def _on_search_focus_in(event):
            if search_entry.get().strip() == 'Pesquisar por nome ou matrícula...':
                search_entry.delete(0, tk.END)
                search_entry.config(fg='black')

        def _on_search_focus_out(event):
            if not search_entry.get().strip():
                search_entry.insert(0, 'Pesquisar por nome ou matrícula...')
                search_entry.config(fg='grey')

        search_entry.insert(0, 'Pesquisar por nome ou matrícula...')
        search_entry.config(fg='grey')
        search_entry.bind('<FocusIn>', _on_search_focus_in)
        search_entry.bind('<FocusOut>', _on_search_focus_out)
        
        # Frame para adicionar estudante
        add_frame = tk.LabelFrame(
            self.students_frame,
            text="Adicionar Novo Estudante",
            font=('Arial', 11, 'bold'),
            bg='#E3F2FD',
            padx=10,
            pady=10
        )
        add_frame.pack(fill='x', padx=10, pady=10)
        
        fields_frame = tk.Frame(add_frame, bg='#E3F2FD')
        fields_frame.pack(fill='x')
        
        tk.Label(fields_frame, text="Matrícula:", bg='#E3F2FD').grid(row=0, column=0, sticky='w', pady=5)
        self.student_id_entry = tk.Entry(fields_frame, width=20)
        self.student_id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(fields_frame, text="Nome:", bg='#E3F2FD').grid(row=0, column=2, sticky='w', pady=5)
        self.student_name_entry = tk.Entry(fields_frame, width=30)
        self.student_name_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(fields_frame, text="Email:", bg='#E3F2FD').grid(row=0, column=4, sticky='w', pady=5)
        self.student_email_entry = tk.Entry(fields_frame, width=30)
        self.student_email_entry.grid(row=0, column=5, padx=5, pady=5)
        
        btn_add_student = tk.Button(
            add_frame,
            text="➕ Adicionar Estudante",
            command=self.add_student,
            bg='#2196F3',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        btn_add_student.pack(pady=10)
        Tooltip(btn_add_student, 'Adicionar um novo estudante ao sistema')
        
        # Treeview para listar estudantes
        list_frame = tk.Frame(self.students_frame)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('ID', 'Nome', 'Email', 'Hash Index', 'Disciplinas')
        self.students_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=150)

        # Aparência: linhas alternadas
        self.students_tree.tag_configure('odd', background='#ffffff')
        self.students_tree.tag_configure('even', background='#f7f7f7')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        
        self.students_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botão de remover
        btn_remove = tk.Button(
            self.students_frame,
            text="🗑️ Remover Estudante Selecionado",
            command=self.remove_student,
            bg='#f44336',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        btn_remove.pack(pady=10)
        Tooltip(btn_remove, 'Remover o estudante selecionado da base de dados')
        
        self.refresh_students_list()
    
    def create_courses_tab(self):
        """Criar aba de disciplinas"""
        # Frame para adicionar disciplina
        add_frame = tk.LabelFrame(
            self.courses_frame,
            text="Adicionar Nova Disciplina (Vértice)",
            font=('Arial', 11, 'bold'),
            bg='#F3E5F5',
            padx=10,
            pady=10
        )
        add_frame.pack(fill='x', padx=10, pady=10)
        
        fields_frame = tk.Frame(add_frame, bg='#F3E5F5')
        fields_frame.pack(fill='x')
        
        tk.Label(fields_frame, text="Código:", bg='#F3E5F5').grid(row=0, column=0, sticky='w', pady=5)
        self.course_id_entry = tk.Entry(fields_frame, width=15)
        self.course_id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(fields_frame, text="Nome:", bg='#F3E5F5').grid(row=0, column=2, sticky='w', pady=5)
        self.course_name_entry = tk.Entry(fields_frame, width=40)
        self.course_name_entry.grid(row=0, column=3, padx=5, pady=5)
        
        btn_add_course = tk.Button(
            add_frame,
            text="➕ Adicionar Disciplina",
            command=self.add_course,
            bg='#9C27B0',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        btn_add_course.pack(pady=10)
        Tooltip(btn_add_course, 'Criar uma nova disciplina no sistema')
        
        # Frame para adicionar pré-requisito
        prereq_frame = tk.LabelFrame(
            self.courses_frame,
            text="Adicionar Pré-requisito (Aresta Direcionada)",
            font=('Arial', 11, 'bold'),
            bg='#FFF3E0',
            padx=10,
            pady=10
        )
        prereq_frame.pack(fill='x', padx=10, pady=10)
        
        fields_frame2 = tk.Frame(prereq_frame, bg='#FFF3E0')
        fields_frame2.pack(fill='x')
        
        tk.Label(fields_frame2, text="Disciplina:", bg='#FFF3E0').grid(row=0, column=0, sticky='w', pady=5)
        self.course_from_var = tk.StringVar()
        self.course_from_combo = ttk.Combobox(fields_frame2, textvariable=self.course_from_var, width=30, state='readonly')
        self.course_from_combo.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(fields_frame2, text="→ Requer →", bg='#FFF3E0', font=('Arial', 10, 'bold')).grid(row=0, column=2, padx=10)
        
        tk.Label(fields_frame2, text="Pré-requisito:", bg='#FFF3E0').grid(row=0, column=3, sticky='w', pady=5)
        self.course_to_var = tk.StringVar()
        self.course_to_combo = ttk.Combobox(fields_frame2, textvariable=self.course_to_var, width=30, state='readonly')
        self.course_to_combo.grid(row=0, column=4, padx=5, pady=5)
        
        tk.Button(
            prereq_frame,
            text="➕ Adicionar Pré-requisito",
            command=self.add_prerequisite,
            bg='#FF9800',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        ).pack(pady=10)
        
        # Treeview para listar disciplinas
        list_frame = tk.Frame(self.courses_frame)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('Código', 'Nome', 'Pré-requisitos Diretos', 'Todos os Pré-requisitos (DFS)')
        self.courses_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.courses_tree.heading('Código', text='Código')
        self.courses_tree.column('Código', width=100)
        self.courses_tree.heading('Nome', text='Nome')
        self.courses_tree.column('Nome', width=250)
        self.courses_tree.heading('Pré-requisitos Diretos', text='Pré-requisitos Diretos')
        self.courses_tree.column('Pré-requisitos Diretos', width=250)
        self.courses_tree.heading('Todos os Pré-requisitos (DFS)', text='Todos os Pré-requisitos (DFS)')
        self.courses_tree.column('Todos os Pré-requisitos (DFS)', width=350)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.courses_tree.yview)
        self.courses_tree.configure(yscrollcommand=scrollbar.set)
        
        self.courses_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        # Aparência: linhas alternadas
        self.courses_tree.tag_configure('odd', background='#ffffff')
        self.courses_tree.tag_configure('even', background='#f7f7f7')
        self.refresh_courses_list()
    
    def create_enrollments_tab(self):
        """Criar aba de inscrições"""
        # Frame de inscrição
        enroll_frame = tk.LabelFrame(
            self.enrollments_frame,
            text="Inscrever Estudante em Disciplina",
            font=('Arial', 11, 'bold'),
            bg='#E8F5E9',
            padx=10,
            pady=10
        )
        enroll_frame.pack(fill='x', padx=10, pady=10)
        
        fields_frame = tk.Frame(enroll_frame, bg='#E8F5E9')
        fields_frame.pack(fill='x')
        
        tk.Label(fields_frame, text="Estudante:", bg='#E8F5E9').grid(row=0, column=0, sticky='w', pady=5)
        self.enroll_student_var = tk.StringVar()
        self.enroll_student_combo = ttk.Combobox(fields_frame, textvariable=self.enroll_student_var, width=40, state='readonly')
        self.enroll_student_combo.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(fields_frame, text="Disciplina:", bg='#E8F5E9').grid(row=0, column=2, sticky='w', pady=5, padx=(20, 0))
        self.enroll_course_var = tk.StringVar()
        self.enroll_course_combo = ttk.Combobox(fields_frame, textvariable=self.enroll_course_var, width=40, state='readonly')
        self.enroll_course_combo.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Button(
            enroll_frame,
            text="✓ Verificar e Inscrever",
            command=self.enroll_student,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        ).pack(pady=10)
        
        # Frame de resultados
        result_frame = tk.LabelFrame(
            self.enrollments_frame,
            text="Resultado da Verificação",
            font=('Arial', 11, 'bold'),
            padx=10,
            pady=10
        )
        result_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=15,
            font=('Courier', 10),
            wrap=tk.WORD
        )
        self.result_text.pack(fill='both', expand=True)
        
        # Estatísticas
        stats_frame = tk.Frame(self.enrollments_frame, bg='white')
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="",
            font=('Arial', 11),
            bg='white',
            justify='left'
        )
        self.stats_label.pack(pady=10)
        
        self.update_enrollment_combos()
        self.update_statistics()
    
    def create_analysis_tab(self):
        """Criar aba de análise de complexidade"""
        content_frame = tk.Frame(self.analysis_frame, bg='white')
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        title = tk.Label(
            content_frame,
            text="Análise de Complexidade Algorítmica",
            font=('Arial', 16, 'bold'),
            bg='white'
        )
        title.pack(pady=20)
        
        # Hash Table
        hash_frame = tk.LabelFrame(
            content_frame,
            text="Hash Table (Gestão de Estudantes)",
            font=('Arial', 12, 'bold'),
            bg='#E3F2FD',
            padx=15,
            pady=15
        )
        hash_frame.pack(fill='x', pady=10)
        
        hash_text = """
        ✓ Inserção: O(1) - Tempo constante médio
        ✓ Busca: O(1) - Acesso direto através do índice hash
        ✓ Remoção: O(1) - Remoção direta
        
        Função Hash utilizada: h(k) = (Σ(k[i] × 31^i)) mod m
        onde m é o tamanho da tabela (100 slots)
        
        Técnica de resolução de colisões: Chaining (listas encadeadas)
        """
        
        tk.Label(
            hash_frame,
            text=hash_text,
            font=('Courier', 10),
            bg='#E3F2FD',
            justify='left'
        ).pack(anchor='w')
        
        # Grafo
        graph_frame = tk.LabelFrame(
            content_frame,
            text="Grafo Direcionado (Estrutura de Disciplinas)",
            font=('Arial', 12, 'bold'),
            bg='#F3E5F5',
            padx=15,
            pady=15
        )
        graph_frame.pack(fill='x', pady=10)
        
        graph_text = """
        ✓ Adicionar vértice (disciplina): O(1)
        ✓ Adicionar aresta (pré-requisito): O(1)
        ✓ Busca em Profundidade (DFS): O(V + E)
          - V = número de vértices (disciplinas)
          - E = número de arestas (pré-requisitos)
        
        ✓ Verificação de pré-requisitos: O(V + E)
          - Utiliza DFS para percorrer todos os pré-requisitos
          - Detecta dependências transitivas
        
        ✓ Detecção de ciclos: O(V + E)
          - Previne dependências circulares inválidas
        """
        
        tk.Label(
            graph_frame,
            text=graph_text,
            font=('Courier', 10),
            bg='#F3E5F5',
            justify='left'
        ).pack(anchor='w')
        
        # Referências
        ref_frame = tk.LabelFrame(
            content_frame,
            text="Referências Teóricas",
            font=('Arial', 12, 'bold'),
            bg='#FFF3E0',
            padx=15,
            pady=15
        )
        ref_frame.pack(fill='x', pady=10)
        
        ref_text = """
        📚 Gagniuc, P. A., & Toderici, M. (2025). Hash Tables as Engines of 
           Randomness at the Limits of Computation: A Unified Review of Algorithms. 
           Algorithms, 18(12), 804.
        
        📚 Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). 
           Introduction to Algorithms (4th ed.). MIT Press.
        
        📚 Knuth, D. E. (1973). The Art of Computer Programming, Volume 3: 
           Sorting and Searching. Addison-Wesley.
        """
        
        tk.Label(
            ref_frame,
            text=ref_text,
            font=('Arial', 9),
            bg='#FFF3E0',
            justify='left'
        ).pack(anchor='w')
    
    def load_data(self):
        """Carregar dados do banco para as estruturas"""
        cursor = self.db.conn.cursor()
        
        # Carregar estudantes na hash table
        cursor.execute("SELECT id, name, email, hash_index FROM students")
        for row in cursor.fetchall():
            self.hash_table.insert(row[0], {
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'hash_index': row[3]
            })
        
        # Carregar disciplinas no grafo
        cursor.execute("SELECT id FROM courses")
        for row in cursor.fetchall():
            self.course_graph.add_vertex(row[0])
        
        # Carregar pré-requisitos
        cursor.execute("SELECT course_id, prerequisite_id FROM prerequisites")
        for row in cursor.fetchall():
            self.course_graph.add_edge(row[0], row[1])
    
    def add_student(self):
        """Adicionar estudante"""
        student_id = self.student_id_entry.get().strip()
        name = self.student_name_entry.get().strip()
        email = self.student_email_entry.get().strip()
        
        if not student_id or not name or not email:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
        
        # Calcular hash index
        hash_index = self.hash_table.hash_function(student_id)
        
        # Inserir na hash table
        self.hash_table.insert(student_id, {
            'id': student_id,
            'name': name,
            'email': email,
            'hash_index': hash_index
        })
        
        # Inserir no banco
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO students VALUES (?, ?, ?, ?, ?)",
                (student_id, name, email, hash_index, datetime.now().isoformat())
            )
            self.db.conn.commit()
            
            messagebox.showinfo("Sucesso", f"Estudante adicionado!\nHash Index: {hash_index}")
            
            # Limpar campos
            self.student_id_entry.delete(0, tk.END)
            self.student_name_entry.delete(0, tk.END)
            self.student_email_entry.delete(0, tk.END)
            
            self.refresh_students_list()
            self.update_enrollment_combos()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Estudante já existe!")
    
    def remove_student(self):
        """Remover estudante"""
        selected = self.students_tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um estudante!")
            return
        
        student_id = self.students_tree.item(selected[0])['values'][0]
        
        if messagebox.askyesno("Confirmar", f"Remover estudante {student_id}?"):
            # Remover da hash table
            self.hash_table.delete(student_id)
            
            # Remover do banco
            cursor = self.db.conn.cursor()
            cursor.execute("DELETE FROM enrollments WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
            self.db.conn.commit()
            
            self.refresh_students_list()
            self.update_enrollment_combos()
            messagebox.showinfo("Sucesso", "Estudante removido!")
    
    def add_course(self):
        """Adicionar disciplina"""
        course_id = self.course_id_entry.get().strip().upper()
        name = self.course_name_entry.get().strip()
        
        if not course_id or not name:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
        
        # Adicionar no grafo
        self.course_graph.add_vertex(course_id)
        
        # Inserir no banco
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO courses VALUES (?, ?, ?)",
                (course_id, name, datetime.now().isoformat())
            )
            self.db.conn.commit()
            
            messagebox.showinfo("Sucesso", "Disciplina adicionada!")
            
            # Limpar campos
            self.course_id_entry.delete(0, tk.END)
            self.course_name_entry.delete(0, tk.END)
            
            self.refresh_courses_list()
            self.update_enrollment_combos()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Disciplina já existe!")
    
    def add_prerequisite(self):
        """Adicionar pré-requisito"""
        course_id = self.course_from_var.get().split(' - ')[0] if self.course_from_var.get() else None
        prereq_id = self.course_to_var.get().split(' - ')[0] if self.course_to_var.get() else None
        
        if not course_id or not prereq_id:
            messagebox.showwarning("Aviso", "Selecione ambas as disciplinas!")
            return
        
        if course_id == prereq_id:
            messagebox.showerror("Erro", "Uma disciplina não pode ser pré-requisito de si mesma!")
            return
        
        # Adicionar aresta no grafo
        self.course_graph.add_edge(course_id, prereq_id)
        
        # Verificar se cria ciclo
        if self.course_graph.has_cycle():
            messagebox.showerror("Erro", "Este pré-requisito criaria uma dependência circular!")
            # Remover aresta
            self.course_graph.graph[course_id].remove(prereq_id)
            return
        
        # Inserir no banco
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO prerequisites VALUES (?, ?)",
                (course_id, prereq_id)
            )
            self.db.conn.commit()
            
            messagebox.showinfo("Sucesso", f"Pré-requisito adicionado: {course_id} → {prereq_id}")
            self.refresh_courses_list()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este pré-requisito já existe!")
    
    def enroll_student(self):
        """Inscrever estudante"""
        student_info = self.enroll_student_var.get()
        course_info = self.enroll_course_var.get()
        
        if not student_info or not course_info:
            messagebox.showwarning("Aviso", "Selecione estudante e disciplina!")
            return
        
        student_id = student_info.split(' - ')[0]
        course_id = course_info.split(' - ')[0]
        
        # Verificar pré-requisitos
        cursor = self.db.conn.cursor()
        
        # Obter disciplinas já inscritas
        cursor.execute(
            "SELECT course_id FROM enrollments WHERE student_id = ?",
            (student_id,)
        )
        enrolled_courses = set(row[0] for row in cursor.fetchall())
        
        # Obter todos os pré-requisitos (DFS)
        all_prereqs = self.course_graph.get_prerequisites(course_id)
        
        # Verificar quais estão faltando
        missing = [p for p in all_prereqs if p not in enrolled_courses]
        
        # Mostrar resultado
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "=" * 80 + "\n")
        self.result_text.insert(tk.END, "VERIFICAÇÃO DE PRÉ-REQUISITOS\n")
        self.result_text.insert(tk.END, "=" * 80 + "\n\n")
        
        cursor.execute("SELECT name FROM students WHERE id = ?", (student_id,))
        student_name = cursor.fetchone()[0]
        cursor.execute("SELECT name FROM courses WHERE id = ?", (course_id,))
        course_name = cursor.fetchone()[0]
        
        self.result_text.insert(tk.END, f"Estudante: {student_name} ({student_id})\n")
        self.result_text.insert(tk.END, f"Disciplina: {course_name} ({course_id})\n\n")
        
        self.result_text.insert(tk.END, f"Pré-requisitos necessários (DFS): {len(all_prereqs)}\n")
        self.result_text.insert(tk.END, f"Disciplinas já cursadas: {len(enrolled_courses)}\n")
        self.result_text.insert(tk.END, f"Pré-requisitos em falta: {len(missing)}\n\n")
        
        if missing:
            self.result_text.insert(tk.END, "❌ INSCRIÇÃO NÃO PERMITIDA\n\n")
            self.result_text.insert(tk.END, "Pré-requisitos em falta:\n")
            for prereq in missing:
                cursor.execute("SELECT name FROM courses WHERE id = ?", (prereq,))
                name = cursor.fetchone()[0]
                self.result_text.insert(tk.END, f"  • {name} ({prereq})\n")
            
            messagebox.showerror("Erro", "Estudante não cumpre os pré-requisitos!")
        else:
            self.result_text.insert(tk.END, "✓ TODOS OS PRÉ-REQUISITOS CUMPRIDOS\n\n")
            
            # Tentar inscrever
            try:
                cursor.execute(
                    "INSERT INTO enrollments VALUES (?, ?, ?)",
                    (student_id, course_id, datetime.now().isoformat())
                )
                self.db.conn.commit()
                
                self.result_text.insert(tk.END, "✓ INSCRIÇÃO REALIZADA COM SUCESSO!\n")
                messagebox.showinfo("Sucesso", "Estudante inscrito!")
                self.update_statistics()
                self.refresh_students_list()
                
            except sqlite3.IntegrityError:
                self.result_text.insert(tk.END, "⚠ Estudante já está inscrito nesta disciplina.\n")
                messagebox.showwarning("Aviso", "Estudante já inscrito!")
    
    def refresh_students_list(self):
        """Atualizar lista de estudantes"""
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT s.id, s.name, s.email, s.hash_index,
                   GROUP_CONCAT(e.course_id, ', ') as courses
            FROM students s
            LEFT JOIN enrollments e ON s.id = e.student_id
            GROUP BY s.id
            ORDER BY s.id
        """)
        
        for i, row in enumerate(cursor.fetchall()):
            courses = row[4] if row[4] else "Nenhuma"
            tag = 'odd' if i % 2 == 0 else 'even'
            self.students_tree.insert('', 'end', values=(
                row[0], row[1], row[2], row[3], courses
            ), tags=(tag,))
    
    def filter_students(self, *args):
        """Filtrar estudantes pela busca"""
        # Proteção: se a Treeview ainda não foi criada, sair
        if not hasattr(self, 'students_tree'):
            return
        search_term = self.search_var.get().lower()
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT s.id, s.name, s.email, s.hash_index,
                   GROUP_CONCAT(e.course_id, ', ') as courses
            FROM students s
            LEFT JOIN enrollments e ON s.id = e.student_id
            WHERE LOWER(s.name) LIKE ? OR s.id LIKE ?
            GROUP BY s.id
            ORDER BY s.id
        """, (f'%{search_term}%', f'%{search_term}%'))
        
        for i, row in enumerate(cursor.fetchall()):
            courses = row[4] if row[4] else "Nenhuma"
            tag = 'odd' if i % 2 == 0 else 'even'
            self.students_tree.insert('', 'end', values=(
                row[0], row[1], row[2], row[3], courses
            ), tags=(tag,))
    
    def refresh_courses_list(self):
        """Atualizar lista de disciplinas"""
        for item in self.courses_tree.get_children():
            self.courses_tree.delete(item)
        
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT id, name FROM courses ORDER BY id")
        
        for i, row in enumerate(cursor.fetchall()):
            course_id = row[0]
            
            # Pré-requisitos diretos
            cursor.execute(
                "SELECT prerequisite_id FROM prerequisites WHERE course_id = ?",
                (course_id,)
            )
            direct_prereqs = [r[0] for r in cursor.fetchall()]
            
            # Todos os pré-requisitos (DFS)
            all_prereqs = self.course_graph.get_prerequisites(course_id)
            
            tag = 'odd' if i % 2 == 0 else 'even'
            self.courses_tree.insert('', 'end', values=(
                course_id,
                row[1],
                ', '.join(direct_prereqs) if direct_prereqs else 'Nenhum',
                ', '.join(all_prereqs) if all_prereqs else 'Nenhum'
            ), tags=(tag,))
        
        # Atualizar combos
        self.update_course_combos()
    
    def update_course_combos(self):
        """Atualizar comboboxes de disciplinas"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT id, name FROM courses ORDER BY name")
        courses = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]
        
        self.course_from_combo['values'] = courses
        self.course_to_combo['values'] = courses
    
    def update_enrollment_combos(self):
        """Atualizar comboboxes de inscrição"""
        cursor = self.db.conn.cursor()
        
        # Estudantes
        cursor.execute("SELECT id, name FROM students ORDER BY name")
        students = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]
        self.enroll_student_combo['values'] = students
        
        # Disciplinas
        cursor.execute("SELECT id, name FROM courses ORDER BY name")
        courses = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]
        self.enroll_course_combo['values'] = courses
    
    def update_statistics(self):
        """Atualizar estatísticas"""
        cursor = self.db.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM courses")
        total_courses = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM enrollments")
        total_enrollments = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM prerequisites")
        total_prereqs = cursor.fetchone()[0]
        
        stats_text = f"""
        📊 Estatísticas do Sistema:
        
        • Total de Estudantes: {total_students}
        • Total de Disciplinas: {total_courses}
        • Total de Inscrições: {total_enrollments}
        • Total de Pré-requisitos (Arestas): {total_prereqs}
        """
        
        self.stats_label.config(text=stats_text)
    
    def on_closing(self):
        """Fechar aplicação"""
        self.db.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AcademicSystemGUI(root)
    root.mainloop()