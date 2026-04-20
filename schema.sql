CREATE DATABASE IF NOT EXISTS optiscale;
USE optiscale;

-- Usuarios (optometristas)
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    sucursal VARCHAR(100),
    rol ENUM('optometrista', 'admin') DEFAULT 'optometrista',
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Pacientes
CREATE TABLE pacientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    telefono VARCHAR(20),
    email VARCHAR(150),
    fecha_nacimiento DATE,
    expediente VARCHAR(50) UNIQUE,
    notas TEXT,
    usuario_id INT NOT NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    INDEX idx_paciente_usuario (usuario_id),
    INDEX idx_paciente_expediente (expediente)
);

-- Consultas (cada visita genera un registro)
CREATE TABLE consultas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    paciente_id INT NOT NULL,
    usuario_id INT NOT NULL,
    fecha_consulta DATE NOT NULL,
    sucursal VARCHAR(100),

    -- OD (Ojo Derecho)
    od_esfera DECIMAL(5,2) DEFAULT 0,
    od_cilindro DECIMAL(5,2) DEFAULT 0,
    od_eje INT DEFAULT 0,
    od_adicion DECIMAL(5,2) DEFAULT 0,

    -- OI (Ojo Izquierdo)
    oi_esfera DECIMAL(5,2) DEFAULT 0,
    oi_cilindro DECIMAL(5,2) DEFAULT 0,
    oi_eje INT DEFAULT 0,
    oi_adicion DECIMAL(5,2) DEFAULT 0,

    -- Diagnostico (flags)
    dx_miopia BOOLEAN DEFAULT FALSE,
    dx_hipermetropia BOOLEAN DEFAULT FALSE,
    dx_astigmatismo BOOLEAN DEFAULT FALSE,
    dx_anisometropia BOOLEAN DEFAULT FALSE,
    dx_presbicia BOOLEAN DEFAULT FALSE,
    dx_ambliopia BOOLEAN DEFAULT FALSE,

    observaciones TEXT,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    INDEX idx_consulta_paciente (paciente_id),
    INDEX idx_consulta_fecha (fecha_consulta)
);
