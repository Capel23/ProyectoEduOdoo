# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Facturacion(models.Model):
    _name = 'eduodoo.facturacion'
    _description = 'Facturación de la Academia'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_emision desc'

    name = fields.Char(string='Número de Factura', readonly=True, copy=False, default='Nuevo')
    fecha_emision = fields.Date(string='Fecha de Emisión', default=fields.Date.today, required=True, tracking=True)
    fecha_pago = fields.Date(string='Fecha de Pago', tracking=True)
    fecha_vencimiento = fields.Date(string='Fecha de Vencimiento')
    
    # Información económica
    cantidad = fields.Float(string='Cantidad', tracking=True, compute='_compute_cantidad', store=True)
    concepto = fields.Char(string='Concepto', tracking=True)
    notas = fields.Text(string='Notas')
    
    # Estado
    state = fields.Selection([
        ('borrador', 'Borrador'),
        ('emitida', 'Emitida'),
        ('pagada', 'Pagada'),
        ('vencida', 'Vencida'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='borrador', tracking=True)
    
    # Método de pago
    metodo_pago = fields.Selection([
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('domiciliacion', 'Domiciliación'),
    ], string='Método de Pago')
    
    color = fields.Integer(string='Color', compute='_compute_color')
    
    # Relaciones
    # Many2one: Una factura pertenece a una matrícula (simula One2One)
    matricula_id = fields.Many2one('eduodoo.matricula', string='Matrícula', ondelete='cascade', tracking=True)
    
    # Campos relacionados de la matrícula (solo se usan si hay matrícula)
    alumno_id = fields.Many2one('eduodoo.alumno', string='Alumno', compute='_compute_alumno_curso', store=True, readonly=True)
    curso_id = fields.Many2one('eduodoo.curso', string='Curso', compute='_compute_alumno_curso', store=True, readonly=True)
    
    # Campos para crear factura sin matrícula previa
    alumno_directo_id = fields.Many2one('eduodoo.alumno', string='Alumno', tracking=True)
    curso_directo_id = fields.Many2one('eduodoo.curso', string='Curso', tracking=True)
    
    @api.depends('matricula_id.alumno_id', 'matricula_id.curso_id', 'alumno_directo_id', 'curso_directo_id')
    def _compute_alumno_curso(self):
        """Computa los campos alumno_id y curso_id a partir de la matrícula o de los campos directos"""
        for record in self:
            if record.matricula_id:
                record.alumno_id = record.matricula_id.alumno_id
                record.curso_id = record.matricula_id.curso_id
            else:
                record.alumno_id = record.alumno_directo_id
                record.curso_id = record.curso_directo_id
    
    @api.depends('matricula_id.precio_final', 'curso_directo_id.precio')
    def _compute_cantidad(self):
        """Computa la cantidad según la matrícula o el curso directo"""
        for record in self:
            if record.matricula_id:
                record.cantidad = record.matricula_id.precio_final
            elif record.curso_directo_id:
                record.cantidad = record.curso_directo_id.precio
            else:
                record.cantidad = 0
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('eduodoo.facturacion.sequence') or 'Nuevo'
        return super(Facturacion, self).create(vals_list)
    
    @api.onchange('matricula_id')
    def _onchange_matricula(self):
        """Limpia los campos directos cuando se selecciona una matrícula"""
        if self.matricula_id:
            self.alumno_directo_id = False
            self.curso_directo_id = False
    
    @api.onchange('curso_directo_id')
    def _onchange_curso_directo(self):
        """Actualiza el concepto cuando se selecciona un curso directamente"""
        if self.curso_directo_id:
            self.concepto = f"Pago de {self.curso_directo_id.name}"
    
    @api.onchange('alumno_directo_id')
    def _onchange_alumno_directo(self):
        """Limpia el curso directo cuando se cambia el alumno"""
        if self.alumno_directo_id and not self.matricula_id:
            self.curso_directo_id = False
            self.concepto = ""
    
    @api.depends('state')
    def _compute_color(self):
        """
        Colores según el estado:
        - Borrador: Gris (0)
        - Emitida: Azul (4)
        - Pagada: Verde (10)
        - Vencida: Naranja (2)
        - Cancelada: Rojo (1)
        """
        for record in self:
            color_map = {
                'borrador': 0,
                'emitida': 4,
                'pagada': 10,
                'vencida': 2,
                'cancelada': 1,
            }
            record.color = color_map.get(record.state, 0)
    
    @api.constrains('cantidad')
    def _check_cantidad(self):
        for record in self:
            if record.state != 'borrador' and record.cantidad <= 0:
                raise ValidationError("La cantidad debe ser mayor que 0.")
    
    @api.constrains('matricula_id', 'alumno_directo_id', 'curso_directo_id')
    def _check_alumno_curso(self):
        """Asegura que hay un origen de alumno y curso"""
        for record in self:
            if not record.matricula_id and (not record.alumno_directo_id or not record.curso_directo_id):
                raise ValidationError("Debes seleccionar una matrícula o proporcionar un alumno y un curso directamente.")
    
    # Métodos de acción
    def action_emitir(self):
        """Emite la factura y crea/confirma la matrícula"""
        for record in self:
            record.state = 'emitida'
            
            # Si no hay matrícula asociada, la creamos
            if not record.matricula_id and record.alumno_directo_id and record.curso_directo_id:
                # Buscar si ya existe una matrícula para este alumno y curso
                matricula_existente = self.env['eduodoo.matricula'].search([
                    ('alumno_id', '=', record.alumno_directo_id.id),
                    ('curso_id', '=', record.curso_directo_id.id),
                    ('state', 'in', ['borrador', 'confirmada']),
                ], limit=1)
                
                if matricula_existente:
                    # Usar la matrícula existente
                    record.matricula_id = matricula_existente
                else:
                    # Crear nueva matrícula
                    nueva_matricula = self.env['eduodoo.matricula'].create({
                        'alumno_id': record.alumno_directo_id.id,
                        'curso_id': record.curso_directo_id.id,
                        'state': 'confirmada',
                        'fecha_confirmacion': fields.Date.today(),
                    })
                    record.matricula_id = nueva_matricula
            
            # Confirmar/actualizar la matrícula
            if record.matricula_id and record.matricula_id.state == 'borrador':
                record.matricula_id.state = 'confirmada'
                record.matricula_id.fecha_confirmacion = fields.Date.today()
    
    def action_pagar(self):
        for record in self:
            record.write({
                'state': 'pagada',
                'fecha_pago': fields.Date.today(),
            })
    
    def action_cancelar(self):
        for record in self:
            record.state = 'cancelada'
    
    def action_borrador(self):
        for record in self:
            record.state = 'borrador'
