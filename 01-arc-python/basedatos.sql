DROP DATABASE IF EXISTS `arc_python`;
CREATE DATABASE IF NOT EXISTS `arc_python` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci */;
USE `arc_python`;

-- Volcando estructura para tabla arc_python.cargos
DROP TABLE IF EXISTS `cargos`;
CREATE TABLE IF NOT EXISTS `cargos` (
  `id` int(25) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) NOT NULL,
  `descripcion` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.cargos: ~7 rows (aproximadamente)
INSERT INTO `cargos` (`id`, `nombre`, `descripcion`) VALUES
	(1, 'Aseguramiento_calidad', NULL),
	(2, 'coordinador de bienestar', NULL),
	(3, 'Egresado', NULL),
	(4, 'Aprendiz', NULL),
	(5, 'Instructor', NULL),
	(6, 'Intructor SENOVA', NULL),
	(7, 'Subdirector', NULL);

-- Volcando estructura para tabla arc_python.centrossena
DROP TABLE IF EXISTS `centrossena`;
CREATE TABLE IF NOT EXISTS `centrossena` (
  `idCentro` int(11) NOT NULL AUTO_INCREMENT,
  `NombreCentro` varchar(100) NOT NULL DEFAULT '',
  `Direccion` varchar(100) NOT NULL DEFAULT '',
  `idregional_fk` int(11) NOT NULL,
  PRIMARY KEY (`idCentro`),
  KEY `FK_centrossena_regional` (`idregional_fk`),
  CONSTRAINT `FK_centrossena_regional` FOREIGN KEY (`idregional_fk`) REFERENCES `regional` (`idregional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.centrossena: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.direccionnacional
DROP TABLE IF EXISTS `direccionnacional`;
CREATE TABLE IF NOT EXISTS `direccionnacional` (
  `idDireccionNacional` int(11) NOT NULL AUTO_INCREMENT,
  `NombreDireccion` varchar(100) NOT NULL,
  PRIMARY KEY (`idDireccionNacional`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.direccionnacional: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.evaluaciones
DROP TABLE IF EXISTS `evaluaciones`;
CREATE TABLE IF NOT EXISTS `evaluaciones` (
  `id_evaluacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_registrocalificado_fk` int(11) DEFAULT NULL,
  `Columna 3` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_evaluacion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.evaluaciones: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.programascentros
DROP TABLE IF EXISTS `programascentros`;
CREATE TABLE IF NOT EXISTS `programascentros` (
  `id_programa` int(11) NOT NULL AUTO_INCREMENT,
  `nombre_programa` varchar(100) NOT NULL,
  `id_centro_fk` int(11) NOT NULL,
  PRIMARY KEY (`id_programa`),
  KEY `FK_programascentros_centrossena` (`id_centro_fk`),
  CONSTRAINT `FK_programascentros_centrossena` FOREIGN KEY (`id_centro_fk`) REFERENCES `centrossena` (`id_centro`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.programascentros: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.regional
DROP TABLE IF EXISTS `regional`;
CREATE TABLE IF NOT EXISTS `regional` (
  `idregional` int(11) NOT NULL AUTO_INCREMENT,
  `Nombre_regional` varchar(100) NOT NULL,
  `idDireccionNacional` int(11) DEFAULT NULL,
  PRIMARY KEY (`idregional`),
  KEY `idDireccionNacional` (`idDireccionNacional`),
  CONSTRAINT `FK_departamentos_direccionnacional` FOREIGN KEY (`idDireccionNacional`) REFERENCES `direccionnacional` (`idDireccionNacional`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.regional: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.registrocalificado
DROP TABLE IF EXISTS `registrocalificado`;
CREATE TABLE IF NOT EXISTS `registrocalificado` (
  `idRegistroCalificado` int(11) NOT NULL AUTO_INCREMENT,
  `codigoRegistro` varchar(100) NOT NULL,
  `FechaInicio` date NOT NULL,
  `FechaFin` date NOT NULL,
  `idPrograma_fk` int(11) NOT NULL,
  PRIMARY KEY (`idRegistroCalificado`),
  UNIQUE KEY `uq_codigoRegistro` (`codigoRegistro`),
  KEY `FK_registrocalificado_programascentros` (`idPrograma_fk`),
  CONSTRAINT `FK_registrocalificado_programascentros` FOREIGN KEY (`idPrograma_fk`) REFERENCES `programascentros` (`id_programa`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.registrocalificado: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.usuarios
DROP TABLE IF EXISTS `usuarios`;
CREATE TABLE IF NOT EXISTS `usuarios` (
  `id` int(25) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(100) DEFAULT NULL,
  `apellidos` varchar(255) DEFAULT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `rol` enum('aseg. Calidad','evaluador') NOT NULL,
  `idcargo_fk` int(25) NOT NULL,
  `ficha` varchar(50) DEFAULT NULL,
  `fecha` date NOT NULL,
  `idcentro_fk` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_email` (`email`),
  KEY `fk_usuario_cargo` (`idcargo_fk`),
  KEY `fk_usuario_centro` (`idcentro_fk`),
  CONSTRAINT `fk_usuario_cargo` FOREIGN KEY (`idcargo_fk`) REFERENCES `cargos` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_usuario_centro` FOREIGN KEY (`idcentro_fk`) REFERENCES `centrossena` (`idCentro`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Volcando datos para la tabla arc_python.usuarios: ~5 rows (aproximadamente)
INSERT INTO `usuarios` (`id`, `nombre`, `apellidos`, `email`, `password`, `rol`, `idcargo_fk`, `ficha`, `fecha`, `idcentro_fk`) VALUES
	(1, 'carlos', 'mulcue', 'carlos/@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 5, NULL, '2026-12-01'),
	(2, 'sara', 'maeli', 'sara1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'aseg. Calidad', 1, NULL, '2026-12-01'),
	(3, 'rene', 'iguita', 'rene1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 2, NULL, '2026-12-01'),
	(4, 'sandra', 'ramirez', 'sandra1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 4, '3409218', '2026-12-01'),
	(5, 'carla', 'jose', 'carla1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 4, '3409218', '2026-12-01');
