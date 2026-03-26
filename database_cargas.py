"""
database_cargas.py
Gestión de la base de datos para Sistema de Registro de Cargas
"""

import sqlite3

class DatabaseCargas:
    def __init__(self, db_name='registro_cargas.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.crear_tablas()
        
    def crear_tablas(self):
        """Crear todas las tablas de la base de datos"""
        
        # Tabla de clientes
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                rut TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Tabla de cargas (registro principal)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cargas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                fecha_hora TEXT NOT NULL,
                patente TEXT NOT NULL,
                chofer_nombre TEXT NOT NULL,
                chofer_rut TEXT NOT NULL,
                observaciones TEXT,
                editado INTEGER DEFAULT 0,
                fecha_edicion TEXT,
                usuario_edicion TEXT,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            )
        ''')
        
        # Tabla de frutas por carga
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS frutas_carga (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                carga_id INTEGER NOT NULL,
                tipo_fruta TEXT NOT NULL,
                bins_total INTEGER NOT NULL,
                bins_madera INTEGER NOT NULL,
                bins_plastico INTEGER NOT NULL,
                peso_bruto REAL DEFAULT 0,
                peso_neto REAL DEFAULT 0,
                orden INTEGER DEFAULT 1,
                editado INTEGER DEFAULT 0,
                FOREIGN KEY (carga_id) REFERENCES cargas(id)
            )
        ''')
        # Migración: agregar columnas si ya existe la tabla sin ellas
        for col in ['peso_bruto', 'peso_neto']:
            try:
                self.cursor.execute(f'ALTER TABLE frutas_carga ADD COLUMN {col} REAL DEFAULT 0')
            except Exception:
                pass
        
        # Tabla de historial de ediciones
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS historial_ediciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                carga_id INTEGER NOT NULL,
                fecha_edicion TEXT NOT NULL,
                usuario TEXT,
                campo_editado TEXT,
                valor_anterior TEXT,
                valor_nuevo TEXT,
                FOREIGN KEY (carga_id) REFERENCES cargas(id)
            )
        ''')
        
        self.conn.commit()
        
    def cerrar(self):
        """Cerrar conexión a la base de datos"""
        if self.conn:
            self.conn.close()