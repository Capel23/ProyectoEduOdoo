# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Matricula(models.Model):
    _name = 'eduodoo.matricula'
    _description = 'Matrícula de Alumno'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_matricula desc'

    name = fields.Char(string='Referencia', compute='_compute_name', store=True)
    fecha_matricula = fields.Date(string='Fecha de Matrícula', default=fields.Date.today, required=True, tracking=True)
    fecha_confirmacion = fields.Date(string='Fecha de Confirmación', tracking=True)
    fecha_pago = fields.Date(string='Fecha de Pago', tracking=True)
    
    # Flujo de estados: Borrador -> Confirmada -> Pagada
    state = fields.Selection([
        ('borrador', 'En Borrador'),
        ('confirmada', 'Confirmada'),
        ('pagada', 'Pagada'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='borrador', required=True, tracking=True)
    
    # Información económica
    precio_curso = fields.Float(string='Precio del Curso', compute='_compute_precio', store=True)
    descuento = fields.Float(string='Descuento (%)', default=0.0)
    precio_final = fields.Float(string='Precio Final', compute='_compute_precio_final', store=True)
    
    notas = fields.Text(string='Notas')
    active = fields.Boolean(string='Activo', default=True)
    color = fields.Integer(string='Color', compute='_compute_color')
    
    # Relaciones
    # Many2one: Una matrícula pertenece a un alumno
    alumno_id = fields.Many2one('eduodoo.alumno', string='Alumno', required=True, ondelete='cascade', tracking=True)
    # Many2one: Una matrícula es para un curso
    curso_id = fields.Many2one('eduodoo.curso', string='Curso', required=True, ondelete='cascade', tracking=True)
    # One2many: Facturas asociadas (relación One2One simulada - normalmente una matrícula tiene una factura)
    factura_ids = fields.One2many('eduodoo.facturacion', 'matricula_id', string='Facturas')
    
    # Campos relacionados
    alumno_email = fields.Char(string='Email Alumno', related='alumno_id.email', readonly=True)
    curso_nivel = fields.Selection(string='Nivel', related='curso_id.nivel', readonly=True)
    
    @api.depends('alumno_id', 'curso_id')
    def _compute_name(self):
        for record in self:
            if record.alumno_id and record.curso_id:
                record.name = f"MAT-{record.alumno_id.name}-{record.curso_id.name}"
            else:
                record.name = "Nueva Matrícula"
    
    @api.depends('curso_id', 'curso_id.precio')
    def _compute_precio(self):
        for record in self:
            record.precio_curso = record.curso_id.precio if record.curso_id else 0.0
    
    @api.depends('precio_curso', 'descuento')
    def _compute_precio_final(self):
        for record in self:
            if record.descuento > 0:
                record.precio_final = record.precio_curso * (1 - record.descuento / 100)
            else:
                record.precio_final = record.precio_curso
    
    @api.depends('state')
    def _compute_color(self):
        """
        Colores según el estado:
        - Borrador: Gris (0)
        - Confirmada: Azul (4)
        - Pagada: Verde (10)
        - Cancelada: Rojo (1)
        """
        for record in self:
            if record.state == 'borrador':
                record.color = 0
            elif record.state == 'confirmada':
                record.color = 4
            elif record.state == 'pagada':
                record.color = 10
            elif record.state == 'cancelada':
                record.color = 1
            else:
                record.color = 0
    
    @api.constrains('descuento')
    def _check_descuento(self):
        for record in self:
            if record.descuento < 0 or record.descuento > 100:
                raise ValidationError("El descuento debe estar entre 0 y 100%.")
    
    @api.constrains('alumno_id', 'curso_id')
    def _check_matricula_unica(self):
        """Un alumno no puede tener dos matrículas activas para el mismo curso"""
        for record in self:
            domain = [
                ('alumno_id', '=', record.alumno_id.id),
                ('curso_id', '=', record.curso_id.id),
                ('id', '!=', record.id),
                ('state', 'not in', ['cancelada']),
            ]
            if self.search_count(domain) > 0:
                raise ValidationError(
                    f"El alumno {record.alumno_id.nombre_completo} ya tiene una matrícula "
                    f"activa para el curso {record.curso_id.name}."
                )
    
    # Métodos de acción para el flujo de estados
    def action_confirmar(self):
        """Confirmar la matrícula"""
        for record in self:
            if record.state != 'borrador':
                raise ValidationError("Solo se pueden confirmar matrículas en borrador.")
            record.write({
                'state': 'confirmada',
                'fecha_confirmacion': fields.Date.today(),
            })
    
    def action_pagar(self):
        """Marcar matrícula como pagada y crear factura"""
        for record in self:
            if record.state != 'confirmada':
                raise ValidationError("Solo se pueden pagar matrículas confirmadas.")
            record.write({
                'state': 'pagada',
                'fecha_pago': fields.Date.today(),
            })
            # Crear factura automáticamente
            self.env['eduodoo.facturacion'].create({
                'matricula_id': record.id,
                'cantidad': record.precio_final,
                'concepto': f"Pago de matrícula: {record.curso_id.name}",
                'fecha_pago': fields.Date.today(),
                'state': 'pagada',
            })
    
    def action_cancelar(self):
        """Cancelar la matrícula"""
        for record in self:
            record.state = 'cancelada'
    
    def action_borrador(self):
        """Volver a borrador"""
        for record in self:
            if record.state == 'pagada':
                raise ValidationError("No se puede volver a borrador una matrícula ya pagada.")
            record.write({
                'state': 'borrador',
                'fecha_confirmacion': False,
            })
