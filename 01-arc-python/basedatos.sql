DROP DATABASE IF EXISTS `arc_python`;
CREATE DATABASE IF NOT EXISTS `arc_python` /*!40100 DEFAULT CHARACTER SET utf8mb4 */;
USE `arc_python`;

-- Volcando estructura para tabla arc_python.centrossena
DROP TABLE IF EXISTS `centrossena`;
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

-- Volcando estructura para tabla arc_python.direccionnacional
DROP TABLE IF EXISTS `direccionnacional`;
CREATE TABLE IF NOT EXISTS `direccionnacional` (
  `idDireccionNacional` int(11) NOT NULL AUTO_INCREMENT,
  `NombreDireccion` varchar(100) NOT NULL,
  PRIMARY KEY (`idDireccionNacional`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.direccionnacional: ~0 rows (aproximadamente)
INSERT INTO `direccionnacional` (`idDireccionNacional`, `NombreDireccion`) VALUES
	(2, 'direcion nacioal');

-- Volcando estructura para tabla arc_python.evaluaciones
DROP TABLE IF EXISTS `evaluaciones`;
CREATE TABLE IF NOT EXISTS `evaluaciones` (
  `id_evaluacion` int(11) NOT NULL AUTO_INCREMENT,
  `id_registrocalificado_fk` int(11) DEFAULT NULL,
  `Columna 3` int(11) DEFAULT NULL,
  PRIMARY KEY (`id_evaluacion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.evaluaciones: ~0 rows (aproximadamente)

-- Volcando estructura para tabla arc_python.programascentros
DROP TABLE IF EXISTS `programascentros`;
CREATE TABLE IF NOT EXISTS `programascentros` (
  `id_programa` int(11) NOT NULL AUTO_INCREMENT,
  `id_centro_fk` int(11) NOT NULL DEFAULT '0',
  `nombre_programa` varchar(50) DEFAULT NULL,
  `codigo_programa` varchar(50) DEFAULT NULL,
  `estado` enum('activo','inactivo','en_renovacion') DEFAULT NULL,
  PRIMARY KEY (`id_programa`),
  UNIQUE KEY `codigo_programa` (`codigo_programa`),
  KEY `FK_programascentros_centrossena` (`id_centro_fk`),
  CONSTRAINT `FK_programascentros_centrossena` FOREIGN KEY (`id_centro_fk`) REFERENCES `centrossena` (`id_centro`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.programascentros: ~0 rows (aproximadamente)
INSERT INTO `programascentros` (`id_programa`, `id_centro_fk`, `nombre_programa`, `codigo_programa`, `estado`) VALUES
	(1, 1, 'ADSO', 'gr2ad5', 'activo');

-- Volcando estructura para tabla arc_python.regional
DROP TABLE IF EXISTS `regional`;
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
DROP TABLE IF EXISTS `registrocalificado`;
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
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.registrocalificado: ~0 rows (aproximadamente)
INSERT INTO `registrocalificado` (`id_registro`, `id_programa_fk`, `codigo_registro`, `fecha_inicio`, `fecha_fin`, `estado_registro`) VALUES
	(1, 1, 'hi79g6dc', '2026-12-02', '2032-12-02', 'vigente');

-- Volcando estructura para tabla arc_python.rol
DROP TABLE IF EXISTS `rol`;
CREATE TABLE IF NOT EXISTS `rol` (
  `id_rol` int(25) NOT NULL AUTO_INCREMENT,
  `nombre_rol` varchar(100) NOT NULL,
  PRIMARY KEY (`id_rol`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.rol: ~7 rows (aproximadamente)
INSERT INTO `rol` (`id_rol`, `nombre_rol`) VALUES
	(1, 'Aseguramiento_calidad'),
	(2, 'coordinador de bienestar'),
	(3, 'Egresado'),
	(4, 'Aprendiz'),
	(5, 'Instructor'),
	(6, 'Intructor SENOVA'),
	(7, 'Subdirector');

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
  `idcentro_fk` int(11) DEFAULT NULL,
  `fecha` date NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_email` (`email`),
  KEY `fk_usuario_cargo` (`idcargo_fk`),
  KEY `FK_usuarios_centros` (`idcentro_fk`),
  CONSTRAINT `FK_usuarios_centros` FOREIGN KEY (`idcentro_fk`) REFERENCES `centrossena` (`id_centro`) ON UPDATE CASCADE,
  CONSTRAINT `fk_usuario_cargo` FOREIGN KEY (`idcargo_fk`) REFERENCES `rol` (`id_rol`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4;

-- Volcando datos para la tabla arc_python.usuarios: ~2 rows (aproximadamente)
INSERT INTO `usuarios` (`id`, `nombre`, `apellidos`, `email`, `password`, `rol`, `idcargo_fk`, `ficha`, `idcentro_fk`, `fecha`) VALUES
	(1, 'beba', 'bebo', 'beba1@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 5, NULL, NULL, '2026-12-01'),
	(2, 'carlos', 'mulcue', 'carlos3@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'aseg. Calidad', 1, NULL, NULL, '2026-12-02'),
	(3, 'a', 'b', 'a@gmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'evaluador', 2, NULL, 4, '2026-12-02');