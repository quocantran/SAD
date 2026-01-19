-- =====================================================
-- SQL Script tạo tất cả databases cho Bookstore Project
-- Chạy: mysql -u root -p < create_databases.sql
-- =====================================================

-- Monolith
CREATE DATABASE IF NOT EXISTS bookstore 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

-- Clean Architecture
CREATE DATABASE IF NOT EXISTS bookstore_clean 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

-- Microservices
CREATE DATABASE IF NOT EXISTS bookstore_customer 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

CREATE DATABASE IF NOT EXISTS bookstore_book 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

CREATE DATABASE IF NOT EXISTS bookstore_cart 
    CHARACTER SET utf8mb4 
    COLLATE utf8mb4_unicode_ci;

-- Hiển thị kết quả
SHOW DATABASES LIKE 'bookstore%';
