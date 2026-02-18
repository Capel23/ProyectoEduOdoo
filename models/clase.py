# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Clase(models.Model):
    _name = 'eduodoo.clase'
    _description = 'Clase/Grupo de la Academia'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nombre del Grupo', required=True, tracking=True)
    codigo = fields.Char(string='Código', required=True)
    descripcion = fields.Text(string='Descripción')
    
    # Horarios
    dia_semana = fields.Selection([
        ('0', 'Lunes'),
        ('1', 'Martes'),
        ('2', 'Miércoles'),
        ('3', 'Jueves'),
        ('4', 'Viernes'),
        ('5', 'Sábado'),
        ('6', 'Domingo'),
    ], string='Día de la Semana', required=True)
    hora_inicio = fields.Float(string='Hora Inicio', required=True, help='Formato decimal: 9.5 = 9:30')
    hora_fin = fields.Float(string='Hora Fin', required=True)
    
    # Capacidad
    capacidad_maxima = fields.Integer(string='Capacidad Máxima', default=25)
    aula = fields.Char(string='Aula/Sala')
    
    fecha_inicio = fields.Date(string='Fecha de Inicio')
    fecha_fin = fields.Date(string='Fecha de Fin')
    active = fields.Boolean(string='Activo', default=True)
    
    # Relaciones
    # Many2one: Una clase pertenece a un curso
    curso_id = fields.Many2one('eduodoo.curso', string='Curso', required=True, ondelete='cascade', tracking=True)
    # Many2one: Una clase tiene un profesor asignado
    profesor_id = fields.Many2one('eduodoo.profesor', string='Profesor', tracking=True)
    # One2many: Una clase tiene varias sesiones
    sesion_ids = fields.One2many('eduodoo.sesion', 'clase_id', string='Sesiones')
    
    # Campos computados
    horario_display = fields.Char(string='Horario', compute='_compute_horario_display')
    total_sesiones = fields.Integer(string='Total Sesiones', compute='_compute_total_sesiones')
    
    @api.depends('dia_semana', 'hora_inicio', 'hora_fin')
    def _compute_horario_display(self):
        dias = {
            '0': 'Lunes', '1': 'Martes', '2': 'Miércoles',
            '3': 'Jueves', '4': 'Viernes', '5': 'Sábado', '6': 'Domingo'
        }
        for record in self:
            if record.dia_semana and record.hora_inicio and record.hora_fin:
                dia = dias.get(record.dia_semana, '')
                # Convertir hora decimal a formato HH:MM
                hora_ini = f"{int(record.hora_inicio):02d}:{int((record.hora_inicio % 1) * 60):02d}"
                hora_f = f"{int(record.hora_fin):02d}:{int((record.hora_fin % 1) * 60):02d}"
                record.horario_display = f"{dia} {hora_ini} - {hora_f}"
            else:
                record.horario_display = ""
    
    @api.depends('sesion_ids')
    def _compute_total_sesiones(self):
        for record in self:
            record.total_sesiones = len(record.sesion_ids)
    
    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(codigo)', 'El código de la clase debe ser único.'),
    ]
