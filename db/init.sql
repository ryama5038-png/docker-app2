-- db/init.sql
CREATE TABLE IF NOT EXISTS menu_items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price INTEGER NOT NULL
);

INSERT INTO menu_items (name, price) VALUES 
('特製ハンバーグ定食', 1200),
('スパイシーカレー', 950),
('季節のサラダ', 600)
ON CONFLICT DO NOTHING;
