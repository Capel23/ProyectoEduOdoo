# -*- coding: utf-8 -*-
{
    'name': 'EduOdoo - Sistema de Gestión de Academia',
    'version': '19.0.1.0.0',
    'summary': 'Sistema Integral de Gestión para una Academia de Cursos',
    'description': """
        EduOdoo - Sistema de Gestión de Academia
        =========================================
        
        Este módulo permite gestionar:
        - Cursos con niveles (A1, A2, B1, B2, C1, C2)
        - Sesiones con control de ocupación
        - Alumnos y matrículas
        - Profesores y sus asignaciones
        - Clases y horarios
        - Facturación de matrículas
        
        Incluye:
        - Campos computados para ocupación
        - Validaciones de horarios y asientos
        - Vistas de calendario y kanban
        - Flujo de estados de matrícula
    """,
    'author': 'EduOdoo Team',
    'category': 'Education',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/demo_data.xml',
        'data/cron_data.xml',
        'views/curso_views.xml',
        'views/sesion_views.xml',
        'views/alumno_views.xml',
        'views/profesor_views.xml',
        'views/clase_views.xml',
        'views/matricula_views.xml',
        'views/facturacion_views.xml',
        'views/menu_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
