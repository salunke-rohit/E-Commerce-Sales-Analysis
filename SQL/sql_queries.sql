CREATE DATABASE ecommerce;

USE ecommerce;

SHOW TABLES;

SELECT * FROM orders;


-- Total Orders
SELECT COUNT(*) AS total_orders
FROM orders;


-- Total Sales
SELECT SUM(Net_Amount) AS total_sales
FROM orders;


-- Top Products by Sales
SELECT
    Product,
    SUM(Net_Amount) AS sales
FROM orders
GROUP BY Product
ORDER BY sales DESC;


-- City Wise Sales
SELECT
    City,
    SUM(Net_Amount) AS sales
FROM orders
GROUP BY City
ORDER BY sales DESC;


-- Monthly Sales
SELECT
    Month,
    SUM(Net_Amount) AS sales
FROM orders
GROUP BY Month
ORDER BY Month;


-- Highest Profit Products
SELECT
    Product,
    SUM(Profit) AS profit
FROM orders
GROUP BY Product
ORDER BY profit DESC;


-- Orders by Payment Mode
SELECT
    Payment_Mode,
    COUNT(*) AS total_orders
FROM orders
GROUP BY Payment_Mode;


-- Cancelled Orders
SELECT *
FROM orders
WHERE Order_Status = 'Cancelled';