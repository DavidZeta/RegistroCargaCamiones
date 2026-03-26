"""
logica_cargas.py
Funciones de lógica de negocio
"""

import sqlite3
from datetime import datetime

class LogicaCargas:
    def __init__(self, db):
        self.db = db
        
    # =============== CLIENTES ===============
    
    def agregar_cliente(self, nombre, rut):
        """Agregar un nuevo cliente"""
        try:
            self.db.cursor.execute(
                'INSERT INTO clientes (nombre, rut) VALUES (?, ?)',
                (nombre, rut)
            )
            self.db.conn.commit()
            return True, "Cliente agregado correctamente", self.db.cursor.lastrowid
        except sqlite3.IntegrityError:
            return False, "El RUT ya está registrado", None
        except Exception as e:
            return False, f"Error: {str(e)}", None
            
    def obtener_clientes(self):
        """Obtener todos los clientes"""
        self.db.cursor.execute('SELECT id, nombre, rut FROM clientes ORDER BY nombre')
        return self.db.cursor.fetchall()
        
    def buscar_clientes(self, busqueda):
        """Buscar clientes por nombre o RUT"""
        self.db.cursor.execute(
            'SELECT id, nombre, rut FROM clientes WHERE nombre LIKE ? OR rut LIKE ? ORDER BY nombre',
            (f'%{busqueda}%', f'%{busqueda}%')
        )
        return self.db.cursor.fetchall()
        
    def obtener_cliente_por_id(self, cliente_id):
        """Obtener datos de un cliente"""
        self.db.cursor.execute('SELECT id, nombre, rut FROM clientes WHERE id = ?', (cliente_id,))
        return self.db.cursor.fetchone()
        
    # =============== CARGAS ===============
    
    def registrar_carga(self, cliente_id, patente, chofer_nombre, chofer_rut, observaciones, frutas_data):
        """
        Registrar una nueva carga
        frutas_data = [
            {'tipo': 'Cerezas', 'total': 100, 'madera': 60, 'plastico': 40},
            {'tipo': 'Manzanas', 'total': 50, 'madera': 30, 'plastico': 20}  # opcional
        ]
        """
        try:
            fecha_hora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Insertar carga
            self.db.cursor.execute('''
                INSERT INTO cargas (cliente_id, fecha_hora, patente, chofer_nombre, chofer_rut, observaciones)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (cliente_id, fecha_hora, patente, chofer_nombre, chofer_rut, observaciones))
            
            carga_id = self.db.cursor.lastrowid
            
            # Insertar frutas
            for i, fruta in enumerate(frutas_data, 1):
                self.db.cursor.execute('''
                    INSERT INTO frutas_carga (carga_id, tipo_fruta, bins_total, bins_madera, bins_plastico, peso_bruto, peso_neto, orden)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (carga_id, fruta['tipo'], fruta['total'], fruta['madera'], fruta['plastico'],
                      fruta.get('peso_bruto', 0), fruta.get('peso_neto', 0), i))
            
            self.db.conn.commit()
            return True, f"Carga registrada correctamente. ID: {carga_id}"
        except Exception as e:
            return False, f"Error al registrar carga: {str(e)}"
            

    def editar_cliente(self, cliente_id, nombre, rut):
        """Editar nombre y/o RUT de un cliente existente"""
        try:
            self.db.cursor.execute(
                'UPDATE clientes SET nombre = ?, rut = ? WHERE id = ?',
                (nombre, rut, cliente_id)
            )
            self.db.conn.commit()
            return True, "Cliente actualizado correctamente"
        except sqlite3.IntegrityError:
            return False, "El RUT ya está registrado en otro cliente"
        except Exception as e:
            return False, f"Error: {str(e)}"

    def eliminar_cliente(self, cliente_id):
        """Eliminar un cliente y todas sus cargas asociadas"""
        try:
            # Obtener cargas del cliente
            self.db.cursor.execute('SELECT id FROM cargas WHERE cliente_id = ?', (cliente_id,))
            cargas = self.db.cursor.fetchall()
            for (carga_id,) in cargas:
                self.db.cursor.execute('DELETE FROM frutas_carga WHERE carga_id = ?', (carga_id,))
                self.db.cursor.execute('DELETE FROM historial_ediciones WHERE carga_id = ?', (carga_id,))
            self.db.cursor.execute('DELETE FROM cargas WHERE cliente_id = ?', (cliente_id,))
            self.db.cursor.execute('DELETE FROM clientes WHERE id = ?', (cliente_id,))
            self.db.conn.commit()
            n = len(cargas)
            return True, f"Cliente eliminado correctamente ({n} carga{'s' if n!=1 else ''} asociada{'s' if n!=1 else ''} también eliminada{'s' if n!=1 else ''})"
        except Exception as e:
            return False, f"Error al eliminar cliente: {str(e)}"

    def obtener_cargas_cliente(self, cliente_id):
        """Obtener todas las cargas de un cliente"""
        self.db.cursor.execute('''
            SELECT c.id, c.fecha_hora, c.patente, c.chofer_nombre, c.chofer_rut, 
                   c.observaciones, c.editado, c.fecha_edicion, c.usuario_edicion
            FROM cargas c
            WHERE c.cliente_id = ?
            ORDER BY c.fecha_hora DESC
        ''', (cliente_id,))
        return self.db.cursor.fetchall()
        
    def obtener_frutas_carga(self, carga_id):
        """Obtener las frutas de una carga específica"""
        self.db.cursor.execute('''
            SELECT id, tipo_fruta, bins_total, bins_madera, bins_plastico, peso_bruto, peso_neto, orden, editado
            FROM frutas_carga
            WHERE carga_id = ?
            ORDER BY orden
        ''', (carga_id,))
        return self.db.cursor.fetchall()
        
    def obtener_carga_completa(self, carga_id):
        """Obtener datos completos de una carga (para edición)"""
        # Datos de la carga
        self.db.cursor.execute('''
            SELECT id, cliente_id, fecha_hora, patente, chofer_nombre, chofer_rut, observaciones
            FROM cargas WHERE id = ?
        ''', (carga_id,))
        carga = self.db.cursor.fetchone()
        
        # Frutas de la carga
        frutas = self.obtener_frutas_carga(carga_id)
        
        return carga, frutas
        
    # =============== EDICIÓN ===============
    
    def editar_carga(self, carga_id, patente, chofer_nombre, chofer_rut, observaciones, frutas_data, usuario="Sistema"):
        """Editar una carga existente"""
        try:
            fecha_edicion = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Obtener valores anteriores para el historial
            carga_anterior, frutas_anteriores = self.obtener_carga_completa(carga_id)
            
            # Registrar cambios en historial
            cambios = []
            if carga_anterior[3] != patente:
                cambios.append(('patente', carga_anterior[3], patente))
            if carga_anterior[4] != chofer_nombre:
                cambios.append(('chofer_nombre', carga_anterior[4], chofer_nombre))
            if carga_anterior[5] != chofer_rut:
                cambios.append(('chofer_rut', carga_anterior[5], chofer_rut))
            if carga_anterior[6] != observaciones:
                cambios.append(('observaciones', carga_anterior[6], observaciones))
            
            # Guardar cambios en historial
            for campo, valor_anterior, valor_nuevo in cambios:
                self.db.cursor.execute('''
                    INSERT INTO historial_ediciones (carga_id, fecha_edicion, usuario, campo_editado, valor_anterior, valor_nuevo)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (carga_id, fecha_edicion, usuario, campo, valor_anterior, valor_nuevo))
            
            # Actualizar carga
            self.db.cursor.execute('''
                UPDATE cargas 
                SET patente = ?, chofer_nombre = ?, chofer_rut = ?, observaciones = ?,
                    editado = 1, fecha_edicion = ?, usuario_edicion = ?
                WHERE id = ?
            ''', (patente, chofer_nombre, chofer_rut, observaciones, fecha_edicion, usuario, carga_id))
            
            # Actualizar frutas
            for i, fruta in enumerate(frutas_data, 1):
                # Verificar si hay cambios en frutas
                if i <= len(frutas_anteriores):
                    fruta_anterior = frutas_anteriores[i-1]
                    if (fruta_anterior[1] != fruta['tipo'] or 
                        fruta_anterior[2] != fruta['total'] or
                        fruta_anterior[3] != fruta['madera'] or
                        fruta_anterior[4] != fruta['plastico']):
                        
                        self.db.cursor.execute('''
                            UPDATE frutas_carga
                            SET tipo_fruta = ?, bins_total = ?, bins_madera = ?, bins_plastico = ?,
                                peso_bruto = ?, peso_neto = ?, editado = 1
                            WHERE carga_id = ? AND orden = ?
                        ''', (fruta['tipo'], fruta['total'], fruta['madera'], fruta['plastico'],
                              fruta.get('peso_bruto', 0), fruta.get('peso_neto', 0), carga_id, i))
                        
                        # Registrar en historial
                        self.db.cursor.execute('''
                            INSERT INTO historial_ediciones (carga_id, fecha_edicion, usuario, campo_editado, valor_anterior, valor_nuevo)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (carga_id, fecha_edicion, usuario, f'fruta_{i}', 
                              f'{fruta_anterior[1]}:{fruta_anterior[2]}:{fruta_anterior[3]}:{fruta_anterior[4]}',
                              f'{fruta["tipo"]}:{fruta["total"]}:{fruta["madera"]}:{fruta["plastico"]}'))
            
            self.db.conn.commit()
            return True, "Carga actualizada correctamente"
        except Exception as e:
            return False, f"Error al editar carga: {str(e)}"
            
    def obtener_historial_ediciones(self, carga_id):
        """Obtener historial de ediciones de una carga"""
        self.db.cursor.execute('''
            SELECT fecha_edicion, usuario, campo_editado, valor_anterior, valor_nuevo
            FROM historial_ediciones
            WHERE carga_id = ?
            ORDER BY fecha_edicion DESC
        ''', (carga_id,))
        return self.db.cursor.fetchall()
        
    # =============== ELIMINACIÓN ===============

    def eliminar_carga(self, carga_id):
        """Eliminar una carga y sus frutas asociadas"""
        try:
            # Eliminar frutas de la carga
            self.db.cursor.execute('DELETE FROM frutas_carga WHERE carga_id = ?', (carga_id,))
            # Eliminar historial de ediciones
            self.db.cursor.execute('DELETE FROM historial_ediciones WHERE carga_id = ?', (carga_id,))
            # Eliminar la carga
            self.db.cursor.execute('DELETE FROM cargas WHERE id = ?', (carga_id,))
            self.db.conn.commit()
            return True, f"Carga #{carga_id} eliminada correctamente."
        except Exception as e:
            return False, f"Error al eliminar carga: {str(e)}"


    # =============== CÁLCULO DE PESO ===============

    PESO_BIN_MADERA   = 60   # kg por bin de madera
    PESO_BIN_PLASTICO = 45   # kg por bin de plástico

    def calcular_peso_neto(self, peso_bruto, bins_madera, bins_plastico):
        """Calcular peso neto descontando el peso de los bins"""
        try:
            peso_bruto    = float(peso_bruto)
            bins_madera   = int(bins_madera)
            bins_plastico = int(bins_plastico)
            descuento     = (bins_madera * self.PESO_BIN_MADERA) + (bins_plastico * self.PESO_BIN_PLASTICO)
            peso_neto     = peso_bruto - descuento
            return True, peso_neto, descuento
        except (ValueError, TypeError):
            return False, 0, 0

    # =============== VALIDACIONES ===============

    def validar_bins(self, total, madera, plastico):
        """Validar que la suma de bins coincida"""
        try:
            total = int(total)
            madera = int(madera)
            plastico = int(plastico)
            
            if madera + plastico != total:
                return False, f"Error: Bins madera ({madera}) + Bins plástico ({plastico}) = {madera + plastico}, pero el total es {total}"
            
            return True, "Validación correcta"
        except ValueError:
            return False, "Los valores de bins deben ser números enteros"