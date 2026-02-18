# -*- coding: utf-8 -*-
from odoo import models, fields, api


class Curso(models.Model):
    _name = 'eduodoo.curso'
    _description = 'Curso de la Academia'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Título', required=True, tracking=True)
    descripcion = fields.Text(string='Descripción')
    nivel = fields.Selection([
        ('a1', 'A1 - Principiante'),
        ('a2', 'A2 - Elemental'),
        ('b1', 'B1 - Intermedio'),
        ('b2', 'B2 - Intermedio Alto'),
        ('c1', 'C1 - Avanzado'),
        ('c2', 'C2 - Maestría'),
    ], string='Nivel', required=True, default='a1', tracking=True)
    precio = fields.Float(string='Precio', required=True, tracking=True)
    active = fields.Boolean(string='Activo', default=True)
    
    # Relaciones
    # Many2many: Un curso puede ser impartido por varios profesores
    profesor_ids = fields.Many2many(
        'eduodoo.profesor',
        'eduodoo_curso_profesor_rel',
        'curso_id',
        'profesor_id',
        string='Profesores'
    )
    # One2many: Un curso tiene varias sesiones
    sesion_ids = fields.One2many('eduodoo.sesion', 'curso_id', string='Sesiones')
    # One2many: Un curso tiene varias clases
    clase_ids = fields.One2many('eduodoo.clase', 'curso_id', string='Clases')
    
    # Campos computados
    total_sesiones = fields.Integer(string='Total Sesiones', compute='_compute_total_sesiones', store=True)
    total_alumnos = fields.Integer(string='Total Alumnos Inscritos', compute='_compute_total_alumnos')
    
    @api.depends('sesion_ids')
    def _compute_total_sesiones(self):
        for record in self:
            record.total_sesiones = len(record.sesion_ids)
    
    def _compute_total_alumnos(self):
        for record in self:
            alumnos = set()
            for sesion in record.sesion_ids:
                alumnos.update(sesion.alumno_ids.ids)
            record.total_alumnos = len(alumnos)
