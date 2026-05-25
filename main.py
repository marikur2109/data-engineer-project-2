import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

dbconn = sqlite3.connect('northwind.db')

print('Таблицы в БД:')
tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'",dbconn)
print(tables.to_string(index=False))

print('\n 5 самых дорогих продуктов:')
query1 = """
    SELECT 
        ProductName, 
        UnitPrice
    FROM Products
    ORDER BY UnitPrice DESC
    LIMIT 5
"""
result1 = pd.read_sql(query1,dbconn)
print(result1.to_string(index=False))
print()

print(f"\nВыручка по категориям")
query2 = """
        SELECT
            c.CategoryName,
            ROUND(SUM(od.UnitPrice * od.Quantity), 2) as category_total
        FROM 'Order Details' as od
        JOIN Products p ON od.ProductId = p.ProductId
        JOIN Categories c ON p.CategoryId = c.CategoryId
        GROUP BY c.CategoryName
        ORDER BY category_total DESC
"""
result2 = pd.read_sql(query2,dbconn)
print(result2.to_string(index=False))

print('\nДинамика продаж по месяцам:')
query3 = """
    SELECT
        strftime('%Y-%m', o.OrderDate) AS month,
        ROUND(SUM(od.UnitPrice * od.Quantity), 2) as month_total,
        COUNT(DISTINCT o.OrderId) as total_orders
    FROM Orders o
    JOIN 'Order Details' od ON od.OrderId = o.OrderId
    GROUP BY month
    ORDER BY month DESC
"""
result3 = pd.read_sql(query3,dbconn)
print(result3.to_string(index=False))

print('\nСамый результативный сотрудник(по количеству заказов)')
query4 = """
    SELECT
    e.FirstName,
    e.LastName,
    COUNT(DISTINCT o.OrderId) as order_count
    FROM Orders o
    JOIN Employees e ON o.EmployeeId = e.EmployeeId
    GROUP BY e.EmployeeId
    ORDER BY order_count DESC
    LIMIT 1
"""
result4 = pd.read_sql(query4,dbconn)
print(result4.to_string(index=False))

print("\nРанжирование категорий по выручке (оконная функция RANK):")
query7 = """
    WITH category_total AS (
        SELECT 
            c.CategoryName,
            ROUND(SUM(od.UnitPrice * od.Quantity), 2) AS total_price
        FROM 'Order Details' od
        JOIN Products p ON od.ProductID = p.ProductID
        JOIN Categories c ON p.CategoryID = c.CategoryID
        GROUP BY c.CategoryName
    )
    SELECT 
        CategoryName,
        total_price,
        RANK() OVER (ORDER BY total_price DESC) AS revenue_rank
        FROM category_total
    ORDER BY revenue_rank
"""
result7 = pd.read_sql(query7, dbconn)
print(result7.to_string(index=False))

print("\nСравнение цены товара со средней ценой в категории:")
query8 = """
    SELECT 
        p.ProductName,
        c.CategoryName,
        p.UnitPrice,
        ROUND(AVG(p.UnitPrice) OVER (PARTITION BY c.CategoryID), 2) AS avg_price_in_category,
        ROUND(p.UnitPrice - AVG(p.UnitPrice) OVER (PARTITION BY c.CategoryID), 2) AS price_diff,
        CASE 
            WHEN p.UnitPrice > AVG(p.UnitPrice) OVER (PARTITION BY c.CategoryID) THEN 'Выше среднего'
            WHEN p.UnitPrice < AVG(p.UnitPrice) OVER (PARTITION BY c.CategoryID) THEN 'Ниже среднего'
            ELSE 'Средний'
        END AS price_category
    FROM Products p
    JOIN Categories c ON p.CategoryID = c.CategoryID
    ORDER BY c.CategoryName, p.UnitPrice DESC
    LIMIT 10
"""
result8 = pd.read_sql(query8, dbconn)
print(result8.to_string(index=False))

print("\nГрафик ранжирования категорий")

plt.figure(figsize=(10, 6))
sns.barplot(data=result7, x='total_price', y='CategoryName')
plt.title('Ранжирование категорий по выручке')
plt.xlabel('Выручка, $')
plt.ylabel('Категория')
plt.savefig('category_ranking.png')

print("\nГрафик сравнения цен товаров со средним по категории")
top_products = result8.head(10)
plt.figure(figsize=(12, 6))
x = range(len(top_products))
width = 0.35
plt.bar(x, top_products['UnitPrice'], width, label='Цена товара')
plt.bar([i + width for i in x], top_products['avg_price_in_category'], width, label='Средняя цена в категории')

plt.xlabel('Товары')
plt.ylabel('Цена, $')
plt.title('Сравнение цены товара со средней ценой в категории')
plt.xticks([i + width/2 for i in x], top_products['ProductName'], rotation=45, ha='right')
plt.legend()
plt.tight_layout()
plt.savefig('price_comparison.png')