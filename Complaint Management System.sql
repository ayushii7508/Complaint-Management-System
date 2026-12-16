CREATE DATABASE ComplaintDB;

USE ComplaintDB;
SHOW DATABASES;
USE ComplaintDB;

CREATE TABLE IF NOT EXISTS Customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(15)
);

CREATE TABLE IF NOT EXISTS Complaints (
    complaint_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    complaint_title VARCHAR(100),
    complaint_description TEXT,
    complaint_date DATE,
    status VARCHAR(30) DEFAULT 'Pending',
    FOREIGN KEY (customer_id)
    REFERENCES Customers(customer_id)
);
SHOW TABLES;
SELECT * FROM Complaints;
SELECT * FROM Customers;
SELECT 
    c.complaint_id,
    cu.customer_name,
    cu.email,
    cu.phone,
    c.complaint_title,
    c.complaint_description,
    c.complaint_date,
    c.status
FROM Complaints c
JOIN Customers cu
ON c.customer_id = cu.customer_id;

UPDATE Complaints
SET status = 'Resolved'
WHERE complaint_id = 2;

SELECT * FROM Complaints;

DELETE FROM Complaints
WHERE complaint_id = 3;

SELECT * FROM Complaints;