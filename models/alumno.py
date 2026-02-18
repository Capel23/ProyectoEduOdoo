# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Alumno(models.Model):
    _name = 'eduodoo.alumno'
    _description = 'Alumno de la Academia'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nombre', required=True, tracking=True)
    apellidos = fields.Char(string='Apellidos', required=True)
    nombre_completo = fields.Char(string='Nombre Completo', compute='_compute_nombre_completo', store=True)
    email = fields.Char(string='Email', required=True, tracking=True)
    telefono = fields.Char(string='Teléfono')
    fecha_nacimiento = fields.Date(string='Fecha de Nacimiento')
    direccion = fields.Text(string='Dirección')
    dni = fields.Char(string='DNI/NIE')
    fecha_registro = fields.Date(string='Fecha de Registro', default=fields.Date.today)
    active = fields.Boolean(string='Activo', default=True)
    image = fields.Binary(string='Foto')
    notas = fields.Text(string='Notas')
    
    # Relaciones
    # Many2many: Un alumno puede estar en varias sesiones
    sesion_ids = fields.Many2many(
        'eduodoo.sesion',
        'eduodoo_sesion_alumno_rel',
        'alumno_id',
        'sesion_id',
        string='Sesiones'
    )
    # One2many: Un alumno puede tener varias matrículas
    matricula_ids = fields.One2many('eduodoo.matricula', 'alumno_id', string='Matrículas')
    
    # Campos computados
    total_sesiones = fields.Integer(string='Total Sesiones', compute='_compute_totales')
    total_matriculas = fields.Integer(string='Total Matrículas', compute='_compute_totales')
    
    @api.depends('name', 'apellidos')
    def _compute_nombre_completo(self):
        for record in self:
            record.nombre_completo = f"{record.name} {record.apellidos}" if record.apellidos else record.name
    
    @api.depends('sesion_ids', 'matricula_ids')
    def _compute_totales(self):
        for record in self:
            record.total_sesiones = len(record.sesion_ids)
            record.total_matriculas = len(record.matricula_ids)
    
    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'El email del alumno debe ser único.'),
        ('dni_unique', 'UNIQUE(dni)', 'El DNI/NIE del alumno debe ser único.'),
    ]
