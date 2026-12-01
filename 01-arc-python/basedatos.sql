CREATE DATABASE IF NOT EXISTS arc_python;
USE arc_python;

CREATE TABLE IF NOT EXISTS `direccionnacional` (
  `idDireccionNacional` int(11) NOT NULL AUTO_INCREMENT,
  `NombreDireccion`     varchar(100) NOT NULL,
  PRIMARY KEY (`idDireccionNacional`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE IF NOT EXISTS `regional` (
  `idregional`              int(11) NOT NULL AUTO_INCREMENT,
  `Nombre_regional`         varchar(100) NOT NULL,
  `idDireccionNacional`     int(11) DEFAULT NULL,
  PRIMARY KEY (`idregional`),
  KEY `idDireccionNacional` (`idDireccionNacional`),
  CONSTRAINT `FK_departamentos_direccionnacional` FOREIGN KEY (`idDireccionNacional`) REFERENCES `direccionnacional` (`idDireccionNacional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `centrossena` (
  `idCentro`              int(11) NOT NULL AUTO_INCREMENT,
  `NombreCentro`          varchar(100) NOT NULL DEFAULT '',
  `Direccion`             varchar(100) NOT NULL DEFAULT '',
  `idregional_fk`         int(11) NOT NULL,
  PRIMARY KEY (`idCentro`),
  CONSTRAINT `FK_centrossena_regional` FOREIGN KEY (`idregional_fk`) REFERENCES `regional` (`idregional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `cargos` (
  `id` int(25) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) DEFAULT NULL,
  `puede_evaluar` tinyint(1) NOT NULL DEFAULT 0,
  `es_grupo_ficha` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `usuarios` (
  `id` int(25) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) DEFAULT NULL,
  `apellidos` varchar(255) DEFAULT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `rol` enum('aseg. Calidad', 'evaluador') NOT NULL,
  `idcargo_fk` int(25) NOT NULL,
  `ficha` varchar(50) DEFAULT NULL,
  `fecha` date NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_email` (`email`),
  CONSTRAINT `fk_usuario_cargo` FOREIGN KEY (`idcargo_fk`) REFERENCES `cargos` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `programascentros` (
  `idPrograma` int(11) NOT NULL AUTO_INCREMENT,
  `NombrePrograma` varchar(100) NOT NULL,
  `idCentro_fk` int(11) NOT NULL,
  PRIMARY KEY (`idPrograma`),
  CONSTRAINT `FK_programascentros_centrossena` FOREIGN KEY (`idCentro_fk`) REFERENCES `centrossena` (`idCentro`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `asignaciones` (
  `idAsignacion` int(11) NOT NULL AUTO_INCREMENT,
  `idRegistroCalificado` int(11) NOT NULL,
  `idEvaluador` int(25) NOT NULL,
  `FechaAsignacion` date NOT NULL,
  `EstadoAsignacion` varchar(50) NOT NULL DEFAULT 'Pendiente',
  PRIMARY KEY (`idAsignacion`),
  UNIQUE KEY `uq_asignacion_eval` (`idRegistroCalificado`, `idEvaluador`),
  CONSTRAINT `FK_asignaciones_registro` FOREIGN KEY (`idRegistroCalificado`) REFERENCES `registrocalificado` (`idRegistroCalificado`) ON UPDATE CASCADE,
  CONSTRAINT `FK_asignaciones_evaluador` FOREIGN KEY (`idEvaluador`) REFERENCES `usuarios` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `evaluaciones` (
  `idEvaluacion` int(11) NOT NULL AUTO_INCREMENT,
  `idAsignacion` int(11) NOT NULL,
  `idEvidencia` int(11) NOT NULL,
  `idEscala` int(11) DEFAULT NULL,
  `FechaEvaluacion` date NOT NULL,
  `Observaciones` varchar(200) NOT NULL DEFAULT '',
  `Estado` varchar(200) NOT NULL,
  `calificacion_evidencia` decimal(5,2) NOT NULL,
  PRIMARY KEY (`idEvaluacion`),
  UNIQUE KEY `uq_eval_asignacion_evidencia` (`idAsignacion`, `idEvidencia`),
  CONSTRAINT `FK_evaluaciones_asignacion` FOREIGN KEY (`idAsignacion`) REFERENCES `asignaciones` (`idAsignacion`) ON UPDATE CASCADE,
  CONSTRAINT `FK_evaluaciones_evidencia` FOREIGN KEY (`idEvidencia`) REFERENCES `evidencias` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `FK_evaluaciones_escala` FOREIGN KEY (`idEscala`) REFERENCES `escalacalificacion` (`idEscala`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `registrocalificado` (
  `idRegistroCalificado` int(11) NOT NULL AUTO_INCREMENT,
  `codigoRegistro` varchar(100) NOT NULL,
  `FechaInicio` date NOT NULL,
  `FechaFin` date NOT NULL,
  `idPrograma` int(11) NOT NULL,
  PRIMARY KEY (`idRegistroCalificado`),
  CONSTRAINT `uq_codigoRegistro` UNIQUE (`codigoRegistro`),
  CONSTRAINT `FK_registrocalificado_programascentros` FOREIGN KEY (`idPrograma`) REFERENCES `programascentros` (`idPrograma`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `evaluaciones` (
  `idEvaluacion` int(11) NOT NULL AUTO_INCREMENT,
  `FechaEvaluacion` date NOT NULL,
  `Observaciones` varchar(200) NOT NULL DEFAULT '',
  `Estado` varchar(200) NOT NULL,
  `calificacion_evidencia` decimal(5,0) NOT NULL,
    `idRegistroCalificado` int(11) NOT NULL,
  PRIMARY KEY (`idEvaluacion`),
  CONSTRAINT `FK_evaluaciones_registrocalificado` FOREIGN KEY (`idRegistroCalificado`) REFERENCES `registrocalificado` (`idRegistroCalificado`) ON UPDATE CASCADE   
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `condiciones` (
  `idCondicion` int(11) NOT NULL AUTO_INCREMENT,
  `NombreCondicion` varchar(200) NOT NULL,
  PRIMARY KEY (`idCondicion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE IF NOT EXISTS `evidencias` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `NombreItem` varchar(150) NOT NULL,
  `Descripcion` varchar(200) NOT NULL,
  `idCondicion` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `FK_evidencias_condiciones` FOREIGN KEY (`idCondicion`) REFERENCES `condiciones` (`idCondicion`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;



CREATE TABLE IF NOT EXISTS `escalacalificacion` (
  `idEscala` int(11) NOT NULL AUTO_INCREMENT,
  `NombreEscala` varchar(100) NOT NULL DEFAULT '',
  `ValorMinimo` decimal(5,0) NOT NULL,
  `ValorMaximo` decimal(5,0) NOT NULL,
  `Descripcion` varchar(200) NOT NULL DEFAULT '',
  PRIMARY KEY (`idEscala`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;


CREATE TABLE notas(
    id          int(25) auto_increment not null,
    usuario_id  int(25) not null,
    titulo      varchar(255) not null,
    descripcion mediumtext,
    fecha       date not null,
    CONSTRAINT pk_notas PRIMARY KEY(id),
    CONSTRAINT fk_nota_usuario FOREIGN KEY(usuario_id) REFERENCES usuarios(id)
) ENGINE=InnoDb;