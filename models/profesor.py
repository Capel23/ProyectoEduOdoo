# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Profesor(models.Model):
    _name = 'eduodoo.profesor'
    _description = 'Profesor de la Academia'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nombre', required=True, tracking=True)
    apellidos = fields.Char(string='Apellidos', required=True)
    nombre_completo = fields.Char(string='Nombre Completo', compute='_compute_nombre_completo', store=True)
    email = fields.Char(string='Email')
    telefono = fields.Char(string='Teléfono')
    titulacion = fields.Char(string='Titulación', required=True, tracking=True)
    especialidad = fields.Text(string='Especialidad')
    fecha_contratacion = fields.Date(string='Fecha de Contratación', default=fields.Date.today)
    active = fields.Boolean(string='Activo', default=True)
    image = fields.Binary(string='Foto')
    
    # Relaciones
    # Many2many: Un profesor puede impartir varios cursos
    curso_ids = fields.Many2many(
        'eduodoo.curso',
        'eduodoo_curso_profesor_rel',
        'profesor_id',
        'curso_id',
        string='Cursos que imparte'
    )
    # One2many: Un profesor tiene varias sesiones asignadas
    sesion_ids = fields.One2many('eduodoo.sesion', 'profesor_id', string='Sesiones')
    # One2many: Un profesor tiene varias clases asignadas
    clase_ids = fields.One2many('eduodoo.clase', 'profesor_id', string='Clases')
    
    # Campos computados
    total_cursos = fields.Integer(string='Total Cursos', compute='_compute_totales')
    total_sesiones = fields.Integer(string='Total Sesiones', compute='_compute_totales')
    
    @api.depends('name', 'apellidos')
    def _compute_nombre_completo(self):
        for record in self:
            record.nombre_completo = f"{record.name} {record.apellidos}" if record.apellidos else record.name
    
    @api.depends('curso_ids', 'sesion_ids')
    def _compute_totales(self):
        for record in self:
            record.total_cursos = len(record.curso_ids)
            record.total_sesiones = len(record.sesion_ids)
