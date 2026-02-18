# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta


class Sesion(models.Model):
    _name = 'eduodoo.sesion'
    _description = 'Sesión de Clase'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_inicio desc'

    name = fields.Char(string='Nombre', compute='_compute_name', store=True)
    fecha_inicio = fields.Datetime(string='Fecha de Inicio', required=True, tracking=True)
    fecha_fin = fields.Datetime(string='Fecha de Fin', compute='_compute_fecha_fin', store=True)
    duracion = fields.Float(string='Duración (horas)', required=True, default=1.0, tracking=True)
    num_asientos = fields.Integer(string='Número de Asientos', required=True, default=20, tracking=True)
    active = fields.Boolean(string='Activo', default=True)
    notas = fields.Text(string='Notas')
    color = fields.Integer(string='Color', compute='_compute_color')
    
    # Relaciones
    # Many2one: Una sesión pertenece a un curso
    curso_id = fields.Many2one('eduodoo.curso', string='Curso', required=True, ondelete='cascade', tracking=True)
    # Many2one: Una sesión tiene un profesor
    profesor_id = fields.Many2one('eduodoo.profesor', string='Profesor', required=True, tracking=True)
    # Many2one: Una sesión puede pertenecer a una clase
    clase_id = fields.Many2one('eduodoo.clase', string='Clase')
    # Many2many: Una sesión tiene varios alumnos
    alumno_ids = fields.Many2many(
        'eduodoo.alumno',
        'eduodoo_sesion_alumno_rel',
        'sesion_id',
        'alumno_id',
        string='Alumnos Inscritos'
    )
    
    # Campos computados para ocupación
    asientos_ocupados = fields.Integer(string='Asientos Ocupados', compute='_compute_ocupacion', store=True)
    asientos_disponibles = fields.Integer(string='Asientos Disponibles', compute='_compute_ocupacion', store=True)
    porcentaje_ocupacion = fields.Float(string='% Ocupación', compute='_compute_ocupacion', store=True)
    esta_llena = fields.Boolean(string='Sesión Llena', compute='_compute_ocupacion', store=True)
    
    # Estado de la sesión
    state = fields.Selection([
        ('borrador', 'Borrador'),
        ('confirmada', 'Confirmada'),
        ('en_curso', 'En Curso'),
        ('finalizada', 'Finalizada'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='borrador', tracking=True)
    
    @api.depends('curso_id', 'fecha_inicio')
    def _compute_name(self):
        for record in self:
            if record.curso_id and record.fecha_inicio:
                fecha_str = record.fecha_inicio.strftime('%d/%m/%Y %H:%M') if record.fecha_inicio else ''
                record.name = f"{record.curso_id.name} - {fecha_str}"
            else:
                record.name = "Nueva Sesión"
    
    @api.depends('fecha_inicio', 'duracion')
    def _compute_fecha_fin(self):
        for record in self:
            if record.fecha_inicio and record.duracion:
                record.fecha_fin = record.fecha_inicio + timedelta(hours=record.duracion)
            else:
                record.fecha_fin = False
    
    @api.depends('num_asientos', 'alumno_ids')
    def _compute_ocupacion(self):
        for record in self:
            record.asientos_ocupados = len(record.alumno_ids)
            record.asientos_disponibles = record.num_asientos - record.asientos_ocupados
            if record.num_asientos > 0:
                record.porcentaje_ocupacion = (record.asientos_ocupados / record.num_asientos) * 100
            else:
                record.porcentaje_ocupacion = 0
            record.esta_llena = record.asientos_disponibles <= 0
    
    @api.depends('porcentaje_ocupacion', 'esta_llena')
    def _compute_color(self):
        """
        Calcula el color basado en la ocupación:
        - Verde (10): < 50% ocupación
        - Amarillo (3): 50-80% ocupación
        - Naranja (2): 80-100% ocupación
        - Rojo (1): Sesión llena
        """
        for record in self:
            if record.esta_llena:
                record.color = 1  # Rojo
            elif record.porcentaje_ocupacion >= 80:
                record.color = 2  # Naranja
            elif record.porcentaje_ocupacion >= 50:
                record.color = 3  # Amarillo
            else:
                record.color = 10  # Verde
    
    # Validaciones con @api.constrains
    @api.constrains('profesor_id', 'fecha_inicio', 'duracion')
    def _check_profesor_disponibilidad(self):
        """No permitir que un profesor dé dos sesiones a la misma hora"""
        for record in self:
            if record.profesor_id and record.fecha_inicio and record.duracion:
                # Buscar otras sesiones del mismo profesor que se solapen
                domain = [
                    ('profesor_id', '=', record.profesor_id.id),
                    ('id', '!=', record.id),
                    ('state', 'not in', ['cancelada']),
                ]
                otras_sesiones = self.search(domain)
                
                for sesion in otras_sesiones:
                    if sesion.fecha_inicio and sesion.fecha_fin and record.fecha_fin:
                        # Verificar solapamiento
                        # Se solapan si: inicio1 < fin2 AND fin1 > inicio2
                        if (record.fecha_inicio < sesion.fecha_fin and 
                            record.fecha_fin > sesion.fecha_inicio):
                            raise ValidationError(
                                f"El profesor {record.profesor_id.nombre_completo} ya tiene "
                                f"una sesión programada en ese horario: {sesion.name}"
                            )
    
    @api.constrains('alumno_ids', 'num_asientos')
    def _check_capacidad_maxima(self):
        """Asegurar que el número de alumnos inscritos no supere el número de asientos"""
        for record in self:
            if len(record.alumno_ids) > record.num_asientos:
                raise ValidationError(
                    f"No se puede superar la capacidad máxima de {record.num_asientos} asientos. "
                    f"Actualmente hay {len(record.alumno_ids)} alumnos inscritos."
                )
    
    @api.constrains('duracion')
    def _check_duracion(self):
        """La duración debe ser positiva"""
        for record in self:
            if record.duracion <= 0:
                raise ValidationError("La duración debe ser mayor que 0 horas.")
    
    @api.constrains('num_asientos')
    def _check_num_asientos(self):
        """El número de asientos debe ser positivo"""
        for record in self:
            if record.num_asientos <= 0:
                raise ValidationError("El número de asientos debe ser mayor que 0.")
    
    # Métodos de acción para cambiar estados
    def action_confirmar(self):
        for record in self:
            record.state = 'confirmada'
    
    def action_iniciar(self):
        for record in self:
            record.state = 'en_curso'
    
    def action_finalizar(self):
        for record in self:
            record.state = 'finalizada'
    
    def action_cancelar(self):
        for record in self:
            record.state = 'cancelada'
    
    def action_borrador(self):
        for record in self:
            record.state = 'borrador'

    @api.model
    def _cron_auto_finalizar_sesiones(self):
        """Cron job: finaliza automáticamente las sesiones cuya fecha_fin ya ha pasado"""
        ahora = fields.Datetime.now()
        sesiones = self.search([
            ('state', 'in', ['confirmada', 'en_curso']),
            ('fecha_fin', '<=', ahora),
        ])
        if sesiones:
            sesiones.write({'state': 'finalizada'})
