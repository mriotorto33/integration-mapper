-- Tablas sintéticas con nombres FACTF/CLIE (solo para pruebas en SQLite).

CREATE TABLE FACTF (
    CVE_DOC TEXT NOT NULL,
    FECHA TEXT NOT NULL,
    CVE_CLPV TEXT NOT NULL,
    TOT TEXT NOT NULL
);

CREATE TABLE CLIE (
    CLAVE TEXT NOT NULL PRIMARY KEY,
    NOMBRE TEXT NOT NULL,
    RFC TEXT
);

INSERT INTO CLIE (CLAVE, NOMBRE, RFC) VALUES
    ('C001', 'Comercializadora Norte SA', 'CNO850101AAA'),
    ('C002', 'Servicios del Centro', 'SEC900202BBB'),
    ('C003', 'Proveedor Sur', 'PSU880303CCC'),
    ('C004', '', 'VAC000000VAC'),
    ('C005', 'Distribuidora Pacífico', 'DPA910404DDD'),
    ('C006', 'Mayoreo Express', 'MEX920505EEE'),
    ('C007', 'Cliente vacío', 'VAC930606FFF');

INSERT INTO FACTF (CVE_DOC, FECHA, CVE_CLPV, TOT) VALUES
    ('FAC-001', '01/06/2025', 'C001', '1234.56'),
    ('FAC-002', '02/06/2025', 'C002', '500.00'),
    ('FAC-003', '03/06/2025', 'C003', '45.30'),
    ('FAC-004', '04/06/2025', 'C005', '2000.00'),
    ('FAC-005', '05/06/2025', 'C006', '320.15'),
    ('FAC-006', '15/06/2025', 'C004', '100.00'),
    ('FAC-001', '01/06/2025', 'C001', '99.00'),
    ('FAC-007', '08/06/2025', 'C007', '');