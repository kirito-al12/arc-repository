-- Volcando estructura de base de datos para arc_python
CREATE DATABASE IF NOT EXISTS `arc_python` /*!40100 DEFAULT CHARACTER SET utf8mb4 */;
USE `arc_python`;

-- Volcando estructura para tabla arc_python.asignaciones_evaluacion
CREATE TABLE IF NOT EXISTS `asignaciones_evaluacion` (
  `id_asignacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_evaluacion_fk` int(11) NOT NULL,
  `id_evidencia_fk` int(11) NOT NULL,
  `id_usuario_fk` int(11) NOT NULL,
  `numero_ficha` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `estado_asignacion` enum('pendiente','en_proceso','calificada') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pendiente',
  `valoracion_individual` decimal(4,2) DEFAULT NULL COMMENT 'Escala 1.00 a 5.00',
  `porcentaje_individual` decimal(5,2) DEFAULT NULL COMMENT 'Escala 0.00 a 100.00',
  `observacion` text COLLATE utf8mb4_unicode_ci,
  `fecha_asignacion` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `fecha_calificacion` datetime DEFAULT NULL,
  PRIMARY KEY (`id_asignacion`),
  UNIQUE KEY `uq_eval_evid_usuario` (`id_evaluacion_fk`,`id_evidencia_fk`,`id_usuario_fk`),
  KEY `idx_asig_evaluacion` (`id_evaluacion_fk`),
  KEY `idx_asig_evidencia` (`id_evidencia_fk`),
  KEY `idx_asig_usuario` (`id_usuario_fk`),
  CONSTRAINT `fk_asig_evaluacion` FOREIGN KEY (`id_evaluacion_fk`) REFERENCES `evaluaciones` (`id_evaluacion`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_asig_evidencia` FOREIGN KEY (`id_evidencia_fk`) REFERENCES `evidencias` (`id_evidencia`) ON UPDATE CASCADE,
  CONSTRAINT `fk_asig_usuario` FOREIGN KEY (`id_usuario_fk`) REFERENCES `usuarios` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Volcando datos para la tabla arc_python.asignaciones_evaluacion: ~11 rows (aproximadamente)
INSERT INTO `asignaciones_evaluacion` (`id_asignacion`, `id_evaluacion_fk`, `id_evidencia_fk`, `id_usuario_fk`, `numero_ficha`, `estado_asignacion`, `valoracion_individual`, `porcentaje_individual`, `observacion`, `fecha_asignacion`, `fecha_calificacion`) VALUES
	(1, 1, 83, 1, NULL, 'pendiente', 4.20, 84.00, NULL, '2026-12-07 12:30:04', '2026-12-07 12:33:42'),
	(3, 1, 112, 1, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 12:46:57', NULL),
	(4, 1, 116, 1, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 12:49:26', NULL),
	(5, 1, 100, 7, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 12:56:05', NULL),
	(6, 1, 100, 3, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 12:56:11', NULL),
	(7, 1, 100, 5, '3409218', 'pendiente', NULL, NULL, NULL, '2026-12-07 12:56:46', NULL),
	(8, 2, 83, 1, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 13:48:03', NULL),
	(9, 2, 106, 6, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 13:55:11', NULL),
	(10, 2, 106, 7, NULL, 'calificada', 3.20, 64.00, '[Insatisfactoriamente] por que esta mal', '2026-12-07 13:55:40', '2026-12-07 13:57:42'),
	(11, 3, 111, 1, NULL, 'pendiente', NULL, NULL, NULL, '2026-12-07 14:42:34', NULL),
	(12, 3, 111, 7, NULL, 'calificada', 3.00, 60.00, '[Insatisfactoriamente] esta mal', '2026-12-07 14:42:41', '2026-12-07 14:47:10');

-- Volcando estructura para tabla arc_python.cargos
CREATE TABLE IF NOT EXISTS `cargos` (
  `id_rol` int(25) NOT NULL AUTO_INCREMENT,
  `nombre_rol` varchar(100) NOT NULL,
  PRIMARY KEY (`id_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.cargos: ~7 rows (aproximadamente)
INSERT INTO `cargos` (`id_rol`, `nombre_rol`) VALUES
	(1, 'Aseguramiento_calidad'),
	(2, 'coordinador de bienestar'),
	(3, 'Egresado'),
	(4, 'Aprendiz'),
	(5, 'Instructor'),
	(6, 'Intructor SENOVA'),
	(7, 'Subdirector'),
	(8, 'Dirección General');

-- Volcando estructura para tabla arc_python.centrossena
CREATE TABLE IF NOT EXISTS `centrossena` (
  `id_centro` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_centro` varchar(50) NOT NULL,
  `id_regional_fk` int(11) NOT NULL,
  PRIMARY KEY (`id_centro`),
  KEY `FK_centros_regional` (`id_regional_fk`),
  CONSTRAINT `FK_centros_regional` FOREIGN KEY (`id_regional_fk`) REFERENCES `regional` (`idregional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.centrossena: ~6 rows (aproximadamente)
INSERT INTO `centrossena` (`id_centro`, `nombre_centro`, `id_regional_fk`) VALUES
	(1, 'Agropecuario', 34),
	(2, 'CTPI', 34),
	(3, 'Comercio y Teleinformatica', 34),
	(4, 'CEAI', 35),
	(5, 'CDTI', 35),
	(6, 'Centro de Biotecnología Industrial', 35);

-- Volcando estructura para tabla arc_python.condiciones
CREATE TABLE IF NOT EXISTS `condiciones` (
  `id_condicion` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_condicion` varchar(150) DEFAULT NULL,
  `id_direcciong_fk` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_condicion`),
  KEY `FK_condiciones_direccionnacional` (`id_direcciong_fk`),
  CONSTRAINT `FK_condiciones_direccionnacional` FOREIGN KEY (`id_direcciong_fk`) REFERENCES `direccionnacional` (`idDireccionNacional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.condiciones: ~9 rows (aproximadamente)
INSERT INTO `condiciones` (`id_condicion`, `nombre_condicion`, `id_direcciong_fk`) VALUES
	(1, 'Deniminación', 2),
	(2, 'Justificación', 2),
	(3, 'Aspectos Curriculares', 2),
	(4, 'Organización de actividades académicas y proceso formativo', 2),
	(5, 'Investigación innovacion y/o Creación artistica y cultural', 2),
	(6, 'Relación con el sector externo', 2),
	(7, 'Instructores', 2),
	(8, 'Medios educativos', 2),
	(9, 'Infraestructura Fisica y Tecnológica', 2);

-- Volcando estructura para tabla arc_python.direccionnacional
CREATE TABLE IF NOT EXISTS `direccionnacional` (
  `idDireccionNacional` int(11) NOT NULL AUTO_INCREMENT,
  `NombreDireccion` varchar(100) NOT NULL,
  PRIMARY KEY (`idDireccionNacional`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.direccionnacional: ~0 rows (aproximadamente)
INSERT INTO `direccionnacional` (`idDireccionNacional`, `NombreDireccion`) VALUES
	(2, 'direcion nacioal');

-- Volcando estructura para tabla arc_python.evaluaciones
CREATE TABLE IF NOT EXISTS `evaluaciones` (
  `id_evaluacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_registrocalificado_fk` int(11) DEFAULT NULL,
  `nombre_evaluacion` varchar(120) NOT NULL,
  `fecha_inicio` date DEFAULT NULL,
  `fecha_cierre` date DEFAULT NULL,
  `estado` enum('abierta','en_proceso','cerrada') NOT NULL DEFAULT 'abierta',
  PRIMARY KEY (`id_evaluacion`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.evaluaciones: ~2 rows (aproximadamente)
INSERT INTO `evaluaciones` (`id_evaluacion`, `id_registrocalificado_fk`, `nombre_evaluacion`, `fecha_inicio`, `fecha_cierre`, `estado`) VALUES
	(1, 1, 'Autoevaluación Inicial', NULL, NULL, 'abierta'),
	(2, 2, 'Autoevaluación', NULL, NULL, 'abierta'),
	(3, 4, 'Autoevaluación', NULL, NULL, 'abierta');

-- Volcando estructura para tabla arc_python.evidencias
CREATE TABLE IF NOT EXISTS `evidencias` (
  `id_evidencia` int(11) NOT NULL AUTO_INCREMENT,
  `id_condicion_fk` int(11) DEFAULT NULL,
  `nombre_evidencia` varchar(800) DEFAULT NULL,
  PRIMARY KEY (`id_evidencia`)
) ENGINE=InnoDB AUTO_INCREMENT=124 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.evidencias: ~41 rows (aproximadamente)
INSERT INTO `evidencias` (`id_evidencia`, `id_condicion_fk`, `nombre_evidencia`) VALUES
	(83, 1, '1.1.1.1 - Documento de Análisis de la vigencia de la correlación y correspondencia de la denominación con los contenidos curriculares teniendo en cuenta los siguientes elementos: Diseño curricular, Acta de validación técnica y metodológica, NSCL/ Normas de competencia laboral que se encuentran en el diseño curricular del programa de formación, Soporte del Análisis de variables relacionadas a las Tendencias Sectoriales.'),
	(84, 2, '2.1.1.1 - Documento de Análisis que contenga los siguientes elementos: a) Periodicidad de la oferta (Oferta regular y oferta especial empresarial): Detalle de la oferta del programa, indicando si se aperturó o canceló por falta de demanda. b) Número de personas inscritas y matriculadas c) Número de matriculados vs número de certificados d) Permanencia - Retención'),
	(85, 2, '2.1.1.2 - Documento de Análisis que contega la Empleabilidad de los egresados del programa.'),
	(86, 2, '2.1.1.3 - Documento que contenga el análisis de la Matriz de pertinencia asociada al programa de formación.'),
	(87, 3, '3.1.1.1 - Evidencia que soporte la participación de aprendices e instructores en eventos internacionales, Nacionales (Locales y regionales) relacionados con el programa de formación, tales como: WorldSkills, proyectos para el fortalecimiento tecnológico de los programas de formación del SENA, Simposios, congresos, ponencias, proyectos de investigación, transferencias, entre otros. Esta evidencia se puede fortalecer con: * Acuerdos internacionales aplicables al programa de formación. * Convenios con instituciones (IES y otras) * Actividades que favorecen la internacionalización de instructores y aprendices (movilidad, transferencias de conocimiento, investigación con grupos internacionales, intercambio, bilingüismo, etc.) * Giras técnicas.'),
	(88, 3, '3.1.1.3 - Soportes del vínculo con el sector productivo teniendo en cuenta la etapa Lectiva y productiva del programa de formación. Esta evidencia se puede fortalecer con: Soportes de la vinculación de aprendices para el desarrollo de la etapa productiva (Relación de Contratos de Aprendizaje), entre otras modalidades.'),
	(89, 3, '3.2.2.1 - Soportes de capacitaciones o formación en pedagogía que hayan recibido los instructores del programa. Esta evidencia se puede fortalecer con: Acompañamientos de equipo pedagógico, Acompañamientos técnicos pedagógicos.'),
	(90, 3, '3.2.2.2 - Soporte de Productos de innovación pedagógica y didáctica del equipo ejecutor del programa (Productos de investigación pedagógica, productos técnicos pedagógicos, entre otros)'),
	(91, 3, '3.2.2.3 - Acto administrativo de conformación del equipo pedagógico del centro de formación y las respectivas actas de reunión periódicas.'),
	(92, 3, '3.3.1.1 - Evidencia actualizada de conceptualización teórica y epistemológica del programa.'),
	(93, 3, '3.4.1.1 - Seguimiento y evaluación etapa productiva (GFPI-F-023) de aprendices del programa.'),
	(94, 3, '3.4.1.2 - Lista de verificación aplicación de la ejecución de la Formación (GFPI-F- 025) y/o documentos complementarios utilizados para la verificación de las formaciones presenciales y virtuales.'),
	(95, 3, '3.4.1.3 - Reporte Juicios Evaluativos (Sofia Plus) del programa de formación.'),
	(96, 3, '3.4.1.4 - Actas generadas de equipo Ejecutor del programa.'),
	(97, 3, '3.4.1.5 - Acta de cierre de la formación (revisión y pertinencia, deserción, diseño de programa) de acuerdo al procedimiento de la ejecución de la Formación.'),
	(98, 3, '3.4.1.6 - Actas de Comité de evaluación y seguimiento de aprendices del programa de formación.'),
	(99, 3, '3.4.1.7 - Planes de mejoramiento de aprendices del programa.'),
	(100, 4, '4.1.1.1 - Documento que de cuenta de la correlación de las horas del programa de formación (según diseño curricular y el Registro Calificado del programa) frente a las horas ficha del programa cargadas a la ejecución, teniendo como fuente el Panel de monitoreo y vigilancia.'),
	(101, 4, '4.1.1.2 - Planeación Pedagógica del Programa'),
	(102, 4, '4.1.1.3 - Evidencia de la Organización de actividades en LMS, en concordancia con la planeación pedagógica y modalidad del programa.'),
	(103, 5, '5.1.1.1 - Soporte que el programa imparte la competencia relacionada con Investigación e innovación.'),
	(104, 5, '5.1.1.2 - Soporte de capacitación y/o trasferencia de conocimiento en investigación a instructores del programa de formación'),
	(105, 5, '5.2.1.1 - Evidencia que contenga: 1). Soporte del grupo de investigación y las líneas de investigacion asociadas al programa Formación 2). Registro de Semilleros de investigación Asociados al programa de Formación'),
	(106, 5, '5.2.1.2 - Reporte de la asignación de horas a instructores para investigación en el programa de Formación.'),
	(107, 5, '5.3.1.1 - Evidencia que contenga: 1). Reporte de los proyectos de investigación del Centro de Formación asociados al programa. 2). Productos de investigación asociados al Programa (Libros, Capítulos, artículos, patentes, revistas, publicaciones, entre otros)'),
	(108, 6, '6.1.1.1 - Adjunte las evidencias que apliquen al programa de formación: * Acuerdos y /o Alianzas para el desarrollo del programa de formación * Convenios Docencia Servicio (si aplica) * Actas de intención y proyectos, para el fortalecimiento tecnológico y de los programas de formación del SENA * Convenios derivados para la cadena de formación con las IES. *Entre otros documentos que pueda demostrar la articulación del programa de formación con el sector externo.'),
	(109, 6, '6.1.2.1 - Adjunte las evidencias que apliquen al programa de formación: *Reporte de proyectos presentados por aprendices y/o egresados del programa de formacion a Fondo emprender u Otras fuentes de financiación. * Reporte o acciones del área de emprendimiento asociados al programa. * Soportes de Producción de centros. (si Aplica) * Servicios tecnológicos prestados desde el programa de formación. (Si aplica) *Entre otros documentos que pueda demostrar la interacción con el sector externo que logre evidenciar la vinculación de la comunidad y sector productivo, social, cultural, público y privado.'),
	(110, 6, '6.1.2.2 - Proyectos desarrollados articulados con el Sector externo (Investigación, Productivos, otros)'),
	(111, 6, '6.1.2.3 - Soportes del vínculo con el sector productivo en las diferentes etapas (Lectiva- productiva) y modalidades de etapa productiva, del programa de formación.'),
	(112, 7, '7.1.1.1 - Plantilla de Instructores - Incluyendo las horas de dedicación al programa, con el perfil del instructor asociado, a la competencia del programa'),
	(113, 7, '7.1.1.2 - Anexo 2 Plan de contratación del periodo de Autoevaluación (inicial de cada vigencia) Actas de comité de selección de banco de instructores'),
	(114, 7, '7.1.1.3 - Reporte de contratos del sistema de información de contratistas.'),
	(115, 7, '7.2.1.1 - Evidencias de Talento Humano que contenga: 1) Reportes SEMMI (vinculación / actual) según periodo a evaluar. 2) Participación de instructores del programa en el Plan de Estímulos 3) Informe estadístico de la Participación de instructores en el plan de bienestar'),
	(116, 7, '7.2.1.2 - Informe de capacitaciones o formación en pedagogía técnica y trasversal que hayan recibido los instructores del programa (ENI)'),
	(117, 7, '7.3.1.2 - Evidencia que contenga: 1) Consolidado resultados evaluación del desempeño de instructores del programa. 2) Informes de Supervisión de Contratos. 3) Seguimiento Ejecución de la Formación del programa por medio del GFPI-F-025 y/o documentos complementarios utilizados para la verificación de las formaciones presenciales y virtuales. 4) Reporte de horas asignadas a los instructores del programa de formación registrados en SOFIA Plus en el P02-Gestión de Tiempos labores formativas, académicas, docentes, científicas, culturales y de extensión, Diagrama del instructor.'),
	(118, 8, '8.1.1.1 - Plantilla validación medios Educativos del programa si aplica: Verificación a través la plantilla de los medios educativos en el caso que existan convenios, escenarios de prácticas o ambientes externos.'),
	(119, 8, '8.1.2.1 - Plan de mantenimiento, actualización y reposición de los medios educativos.'),
	(120, 8, '8.2.1.1 - Informe de biblioteca que contenga capacitación y estadísticas de los aprendices e instructores frente al uso de recursos bibliograficos (físicos y digitales) del programa de formación.'),
	(121, 9, '9.1.1.1 - Evidencia que contenga: 1. Fichas técnicas de los ambientes de formación 2. Descripción general de la infraestructura que contribuye al desarrollo de la formación Y convenios o contratos vigentes de infraestructura. (si aplica)'),
	(122, 9, '9.1.1.2 - Plantilla de infraestructura del programa de formación. Nota: (si aplica) En el caso de programas de formación del área de la salud, relacione Actas y/o Informes con análisis de las acciones que realizan conjuntamente el programa con los escenarios de práctica, en sus procesos de certificación, acreditación, reconocimiento como hospital universitario y acciones de mejora. Relacione: Actas y/o Informes que evidencie, en el caso de programas de formación del área de la salud.'),
	(123, 9, '9.1.1.3 - Descripción de la infraestructura tecnológica por parte del operador de servicios tecnológicos.');

-- Volcando estructura para tabla arc_python.evidencias_documentales
CREATE TABLE IF NOT EXISTS `evidencias_documentales` (
  `id_evidencia_doc` int(11) NOT NULL AUTO_INCREMENT,
  `id_evaluacion_fk` int(11) NOT NULL,
  `id_evidencia_fk` int(11) NOT NULL,
  `nombre_archivo` varchar(255) NOT NULL,
  `fecha_carga` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_evidencia_doc`),
  UNIQUE KEY `uk_eval_evid` (`id_evaluacion_fk`,`id_evidencia_fk`),
  KEY `fk_evdoc_evid` (`id_evidencia_fk`),
  CONSTRAINT `fk_evdoc_eval` FOREIGN KEY (`id_evaluacion_fk`) REFERENCES `evaluaciones` (`id_evaluacion`) ON DELETE CASCADE,
  CONSTRAINT `fk_evdoc_evid` FOREIGN KEY (`id_evidencia_fk`) REFERENCES `evidencias` (`id_evidencia`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.evidencias_documentales: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.programas
CREATE TABLE IF NOT EXISTS `programas` (
  `id_programac` int(11) NOT NULL AUTO_INCREMENT,
  `id_direccion_fk` int(11) DEFAULT NULL,
  `nombre_programa` varchar(250) DEFAULT NULL,
  `codigo_programa` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id_programac`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.programas: ~4 rows (aproximadamente)
INSERT INTO `programas` (`id_programac`, `id_direccion_fk`, `nombre_programa`, `codigo_programa`) VALUES
	(1, 4, 'adso', NULL),
	(3, 4, 'Tecnólogo en Gestión de Redes de Datos (12)', NULL),
	(5, 4, 'cosina', NULL),
	(6, 4, 'construccion', NULL);

-- Volcando estructura para tabla arc_python.programascentros
CREATE TABLE IF NOT EXISTS `programascentros` (
  `id_programa` int(11) NOT NULL AUTO_INCREMENT,
  `id_centro_fk` int(11) NOT NULL DEFAULT '0',
  `id_programac_fk` int(11) NOT NULL,
  `nombre_programa` varchar(50) DEFAULT NULL,
  `codigo_programa` varchar(50) DEFAULT NULL,
  `estado` enum('activo','inactivo','en_renovacion') DEFAULT NULL,
  PRIMARY KEY (`id_programa`),
  UNIQUE KEY `codigo_programa` (`codigo_programa`),
  KEY `FK_programascentros_centrossena` (`id_centro_fk`),
  KEY `id_programac_fk` (`id_programac_fk`),
  CONSTRAINT `FK_programascentros_centrossena` FOREIGN KEY (`id_centro_fk`) REFERENCES `centrossena` (`id_centro`) ON UPDATE CASCADE,
  CONSTRAINT `FK_programascentros_programas` FOREIGN KEY (`id_programac_fk`) REFERENCES `programas` (`id_programac`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.programascentros: ~2 rows (aproximadamente)
INSERT INTO `programascentros` (`id_programa`, `id_centro_fk`, `id_programac_fk`, `nombre_programa`, `codigo_programa`, `estado`) VALUES
	(2, 3, 3, 'Tecnólogo en Gestión de Redes de Datos (12)', '56hd43', 'activo'),
	(3, 1, 3, 'Tecnólogo en Gestión de Redes de Datos (12)', 'fs4asf', 'activo'),
	(4, 1, 6, 'construccion', 'ds7ah6', 'activo');

-- Volcando estructura para tabla arc_python.regional
CREATE TABLE IF NOT EXISTS `regional` (
  `idregional` int(11) NOT NULL AUTO_INCREMENT,
  `Nombre_regional` varchar(100) NOT NULL,
  `idDireccionNacional` int(11) DEFAULT NULL,
  PRIMARY KEY (`idregional`),
  KEY `idDireccionNacional` (`idDireccionNacional`),
  CONSTRAINT `FK_departamentos_direccionnacional` FOREIGN KEY (`idDireccionNacional`) REFERENCES `direccionnacional` (`idDireccionNacional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.regional: ~2 rows (aproximadamente)
INSERT INTO `regional` (`idregional`, `Nombre_regional`, `idDireccionNacional`) VALUES
	(34, 'Regional cauca', 2),
	(35, 'Regional valle', 2);

-- Volcando estructura para tabla arc_python.registrocalificado
CREATE TABLE IF NOT EXISTS `registrocalificado` (
  `id_registro` int(11) NOT NULL AUTO_INCREMENT,
  `id_programa_fk` int(11) DEFAULT NULL,
  `codigo_registro` varchar(50) DEFAULT NULL,
  `fecha_inicio` date DEFAULT NULL,
  `fecha_fin` date DEFAULT NULL,
  `estado_registro` enum('vigente','por_renovar','vencido') DEFAULT NULL,
  PRIMARY KEY (`id_registro`),
  UNIQUE KEY `codigo_registro` (`codigo_registro`),
  KEY `FK_registrocalificado_programascentros` (`id_programa_fk`),
  CONSTRAINT `FK_registrocalificado_programascentros` FOREIGN KEY (`id_programa_fk`) REFERENCES `programascentros` (`id_programa`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.registrocalificado: ~3 rows (aproximadamente)
INSERT INTO `registrocalificado` (`id_registro`, `id_programa_fk`, `codigo_registro`, `fecha_inicio`, `fecha_fin`, `estado_registro`) VALUES
	(1, 1, 'hi79g6dc', '2026-12-02', '2032-12-02', 'vigente'),
	(2, 2, 'fst5e4s3', '2024-07-06', '2031-07-06', 'vigente'),
	(3, 3, '12qr23', '2021-04-23', '2028-04-23', 'vigente'),
	(4, 4, '4q6v72h', '2023-03-12', '2030-03-12', 'vigente');

-- Volcando estructura para tabla arc_python.usuarios
CREATE TABLE IF NOT EXISTS `usuarios` (
  `id` int(25) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) DEFAULT NULL,
  `apellidos` varchar(255) DEFAULT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `rol` enum('aseg. Calidad','evaluador','direccion_general') NOT NULL,
  `idcargo_fk` int(25) NOT NULL,
  `ficha` varchar(50) DEFAULT NULL,
  `idcentro_fk` int(11) DEFAULT NULL,
  `fecha` date NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_email` (`email`),
  KEY `fk_usuario_cargo` (`idcargo_fk`),
  KEY `FK_usuarios_centros` (`idcentro_fk`),
  CONSTRAINT `FK_usuarios_centros` FOREIGN KEY (`idcentro_fk`) REFERENCES `centrossena` (`id_centro`) ON UPDATE CASCADE,
  CONSTRAINT `fk_usuario_cargo` FOREIGN KEY (`idcargo_fk`) REFERENCES `cargos` (`id_rol`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.usuarios: ~7 rows (aproximadamente)
INSERT INTO `usuarios` (`id`, `nombre`, `apellidos`, `email`, `password`, `rol`, `idcargo_fk`, `ficha`, `idcentro_fk`, `fecha`) VALUES
	(1, 'beba', 'bebo', 'beba1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 5, NULL, NULL, '2026-12-01'),
	(2, 'carlos', 'mulcue', 'carlos3@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'aseg. Calidad', 1, NULL, NULL, '2026-12-02'),
	(3, 'a', 'b', 'a@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 2, NULL, 4, '2026-12-02'),
	(4, 'carlos', 'apellido', 'carlos1@sena.edu.co', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'direccion_general', 8, NULL, NULL, '2026-12-07'),
	(5, 'manuel', 'sabrano', 'manuel@soy.sena.edu.co', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 4, '3409218', NULL, '2026-12-07'),
	(6, 'saira', 'guutierres', 'saira@sena.edu.co', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 6, NULL, NULL, '2026-12-07'),
	(7, 'julia', 'moros', 'moros1@soy.sena.edu.co', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 7, NULL, NULL, '2026-12-07');

-- Volcando estructura para tabla arc_python.valoraciones_generales
CREATE TABLE IF NOT EXISTS `valoraciones_generales` (
  `id_valoracion_general` int(11) NOT NULL AUTO_INCREMENT,
  `id_evaluacion_fk` int(11) NOT NULL,
  `id_evidencia_fk` int(11) NOT NULL,
  `promedio_general` decimal(4,2) DEFAULT NULL COMMENT 'Promedio de valoraciones individuales (0.00 a 5.00)',
  `porcentaje_general` decimal(5,2) DEFAULT NULL COMMENT 'Porcentaje consolidado (0.00 a 100.00)',
  `total_evaluadores` int(11) NOT NULL DEFAULT '0',
  `comentario_general` text COLLATE utf8mb4_unicode_ci,
  `fecha_actualizacion` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_valoracion_general`),
  UNIQUE KEY `uq_valgen_eval_evid` (`id_evaluacion_fk`,`id_evidencia_fk`),
  KEY `fk_valgen_evidencia` (`id_evidencia_fk`),
  CONSTRAINT `fk_valgen_evaluacion` FOREIGN KEY (`id_evaluacion_fk`) REFERENCES `evaluaciones` (`id_evaluacion`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_valgen_evidencia` FOREIGN KEY (`id_evidencia_fk`) REFERENCES `evidencias` (`id_evidencia`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Volcando datos para la tabla arc_python.valoraciones_generales: ~2 rows (aproximadamente)
INSERT INTO `valoraciones_generales` (`id_valoracion_general`, `id_evaluacion_fk`, `id_evidencia_fk`, `promedio_general`, `porcentaje_general`, `total_evaluadores`, `comentario_general`, `fecha_actualizacion`) VALUES
	(1, 1, 83, 4.20, 84.00, 1, NULL, '2026-12-07 12:33:42'),
	(2, 2, 106, 3.20, 64.00, 1, NULL, '2026-12-07 13:57:42'),
	(3, 3, 111, 3.00, 60.00, 1, NULL, '2026-12-07 14:47:10');