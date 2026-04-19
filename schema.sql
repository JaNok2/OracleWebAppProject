-- ============================================================================
-- Restaurant reservation database schema (Oracle)
-- ============================================================================
-- Run as SYS/SYSTEM to create the application user first, then run the rest
-- of this script as that user.
--
--   CREATE USER restaurant_user IDENTIFIED BY <your_password>;
--   GRANT CONNECT, RESOURCE, CREATE SESSION TO restaurant_user;
--   ALTER USER restaurant_user QUOTA UNLIMITED ON USERS;
-- ============================================================================

-- Customer table
CREATE TABLE Customer (
    customer_id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR2(100) NOT NULL,
    phone       VARCHAR2(20)  NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT uq_customer_name_phone UNIQUE (name, phone)
);

-- Reservation table
CREATE TABLE Reservation (
    reservation_id   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id      NUMBER NOT NULL,
    table_id         NUMBER NOT NULL,
    reservation_date TIMESTAMP NOT NULL,
    guest_count      NUMBER DEFAULT 2 NOT NULL,
    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT fk_reservation_customer
        FOREIGN KEY (customer_id) REFERENCES Customer(customer_id)
        ON DELETE CASCADE,
    CONSTRAINT chk_guest_count CHECK (guest_count > 0),
    CONSTRAINT chk_table_id    CHECK (table_id BETWEEN 1 AND 15)
);

CREATE INDEX idx_reservation_date     ON Reservation(reservation_date);
CREATE INDEX idx_reservation_customer ON Reservation(customer_id);

-- ============================================================================
-- Sample data (optional — comment out if not needed)
-- ============================================================================
INSERT INTO Customer (name, phone) VALUES ('Jan Kowalski', '+48 600 111 222');
INSERT INTO Customer (name, phone) VALUES ('Anna Nowak',   '+48 600 333 444');
INSERT INTO Customer (name, phone) VALUES ('Piotr Lewandowski', '+48 600 555 666');

INSERT INTO Reservation (customer_id, table_id, reservation_date, guest_count)
VALUES (1, 3, TO_TIMESTAMP('2026-05-01 19:00', 'YYYY-MM-DD HH24:MI'), 4);

INSERT INTO Reservation (customer_id, table_id, reservation_date, guest_count)
VALUES (2, 7, TO_TIMESTAMP('2026-05-01 20:30', 'YYYY-MM-DD HH24:MI'), 2);

INSERT INTO Reservation (customer_id, table_id, reservation_date, guest_count)
VALUES (3, 1, TO_TIMESTAMP('2026-05-02 18:00', 'YYYY-MM-DD HH24:MI'), 6);

COMMIT;
