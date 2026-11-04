-- PostgreSQL baseline. Normally apply through Alembic, not both.


CREATE TABLE categories (
	name VARCHAR(120) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
)

;


CREATE TABLE inbox_events (
	provider VARCHAR(30) NOT NULL, 
	event_id VARCHAR(160) NOT NULL, 
	payload JSON NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	attempts INTEGER NOT NULL, 
	error TEXT, 
	next_retry INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (provider, event_id)
)

;


CREATE TABLE login_attempts (
	key VARCHAR(64) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id)
)

;


CREATE TABLE outbox_commands (
	operation_key VARCHAR(180) NOT NULL, 
	kind VARCHAR(30) NOT NULL, 
	payload JSON NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	attempts INTEGER NOT NULL, 
	next_retry INTEGER NOT NULL, 
	error TEXT, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (operation_key)
)

;


CREATE TABLE policy_documents (
	title VARCHAR(160) NOT NULL, 
	content TEXT NOT NULL, 
	version INTEGER NOT NULL, 
	approved BOOLEAN NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id)
)

;


CREATE TABLE search_indexes (
	corpus_hash VARCHAR(64) NOT NULL, 
	model VARCHAR(160) NOT NULL, 
	product_ids JSON NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (corpus_hash)
)

;


CREATE TABLE size_charts (
	name VARCHAR(120) NOT NULL, 
	version INTEGER NOT NULL, 
	measurements JSON NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id)
)

;


CREATE TABLE users (
	email VARCHAR(254) NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	password_hash TEXT NOT NULL, 
	roles JSON NOT NULL, 
	active BOOLEAN NOT NULL, 
	totp_secret VARCHAR(64), 
	pending_totp_secret VARCHAR(64), 
	last_totp_counter INTEGER, 
	cart_revision INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id)
)

;


CREATE TABLE addresses (
	user_id VARCHAR(32) NOT NULL, 
	recipient VARCHAR(120) NOT NULL, 
	phone VARCHAR(30) NOT NULL, 
	line VARCHAR(500) NOT NULL, 
	city VARCHAR(120) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)

;


CREATE TABLE ai_feedback (
	user_id VARCHAR(32), 
	feature VARCHAR(30) NOT NULL, 
	helpful BOOLEAN NOT NULL, 
	index_id VARCHAR(32), 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(index_id) REFERENCES search_indexes (id)
)

;


CREATE TABLE audit_events (
	actor_id VARCHAR(32), 
	action VARCHAR(100) NOT NULL, 
	reference VARCHAR(180) NOT NULL, 
	detail JSON NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(actor_id) REFERENCES users (id)
)

;


CREATE TABLE notifications (
	user_id VARCHAR(32) NOT NULL, 
	operation_key VARCHAR(180) NOT NULL, 
	message TEXT NOT NULL, 
	read BOOLEAN NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	UNIQUE (operation_key)
)

;


CREATE TABLE orders (
	user_id VARCHAR(32) NOT NULL, 
	request_key VARCHAR(100) NOT NULL, 
	fingerprint VARCHAR(64) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	address JSON NOT NULL, 
	total INTEGER NOT NULL, 
	shipping INTEGER NOT NULL, 
	currency VARCHAR(3) NOT NULL, 
	expires_at INTEGER NOT NULL, 
	delivered_at INTEGER, 
	version INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id, request_key), 
	CHECK (total >= 0 AND shipping >= 0), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)

;


CREATE TABLE products (
	slug VARCHAR(160) NOT NULL, 
	title VARCHAR(160) NOT NULL, 
	category_id VARCHAR(32) NOT NULL, 
	size_chart_id VARCHAR(32), 
	description TEXT NOT NULL, 
	material VARCHAR(200) NOT NULL, 
	care TEXT NOT NULL, 
	images JSON NOT NULL, 
	published BOOLEAN NOT NULL, 
	revision INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug), 
	FOREIGN KEY(category_id) REFERENCES categories (id), 
	FOREIGN KEY(size_chart_id) REFERENCES size_charts (id)
)

;


CREATE TABLE sessions (
	token_hash VARCHAR(64) NOT NULL, 
	user_id VARCHAR(32) NOT NULL, 
	csrf VARCHAR(64) NOT NULL, 
	expires_at INTEGER NOT NULL, 
	mfa_verified BOOLEAN NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (token_hash), 
	FOREIGN KEY(user_id) REFERENCES users (id)
)

;


CREATE TABLE payments (
	order_id VARCHAR(32) NOT NULL, 
	provider_ref VARCHAR(160), 
	operation_key VARCHAR(160) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	amount INTEGER NOT NULL, 
	currency VARCHAR(3) NOT NULL, 
	hosted_url TEXT, 
	captured_at INTEGER, 
	error TEXT, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	UNIQUE (provider_ref), 
	UNIQUE (operation_key)
)

;


CREATE TABLE return_requests (
	order_id VARCHAR(32) NOT NULL, 
	request_key VARCHAR(100) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	reason TEXT NOT NULL, 
	decision TEXT, 
	remedy VARCHAR(20) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (order_id, request_key), 
	FOREIGN KEY(order_id) REFERENCES orders (id)
)

;


CREATE TABLE reviews (
	user_id VARCHAR(32) NOT NULL, 
	order_id VARCHAR(32) NOT NULL, 
	product_id VARCHAR(32) NOT NULL, 
	rating INTEGER NOT NULL, 
	text TEXT NOT NULL, 
	published BOOLEAN NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id, order_id, product_id), 
	CHECK (rating >= 1 AND rating <= 5), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
)

;


CREATE TABLE shipments (
	order_id VARCHAR(32) NOT NULL, 
	tracking_ref VARCHAR(160) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (order_id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	UNIQUE (tracking_ref)
)

;


CREATE TABLE variants (
	sku VARCHAR(64) NOT NULL, 
	product_id VARCHAR(32) NOT NULL, 
	size VARCHAR(20) NOT NULL, 
	colour VARCHAR(40) NOT NULL, 
	price INTEGER NOT NULL, 
	active BOOLEAN NOT NULL, 
	PRIMARY KEY (sku), 
	UNIQUE (product_id, size, colour), 
	CHECK (price >= 0), 
	FOREIGN KEY(product_id) REFERENCES products (id)
)

;


CREATE TABLE cart_lines (
	user_id VARCHAR(32) NOT NULL, 
	sku VARCHAR(64) NOT NULL, 
	quantity INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id, sku), 
	CHECK (quantity > 0), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(sku) REFERENCES variants (sku)
)

;


CREATE TABLE inventory (
	sku VARCHAR(64) NOT NULL, 
	on_hand INTEGER NOT NULL, 
	reserved INTEGER NOT NULL, 
	damaged INTEGER NOT NULL, 
	PRIMARY KEY (sku), 
	CHECK (on_hand >= 0 AND reserved >= 0 AND reserved <= on_hand AND damaged >= 0), 
	FOREIGN KEY(sku) REFERENCES variants (sku)
)

;


CREATE TABLE order_lines (
	order_id VARCHAR(32) NOT NULL, 
	sku VARCHAR(64) NOT NULL, 
	snapshot JSON NOT NULL, 
	quantity INTEGER NOT NULL, 
	unit_price INTEGER NOT NULL, 
	discount INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (order_id, sku), 
	CHECK (quantity > 0 AND unit_price >= 0 AND discount >= 0 AND discount <= quantity * unit_price), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(sku) REFERENCES variants (sku)
)

;


CREATE TABLE refunds (
	payment_id VARCHAR(32) NOT NULL, 
	request_id VARCHAR(32), 
	operation_key VARCHAR(160) NOT NULL, 
	provider_ref VARCHAR(160), 
	amount INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	reason TEXT NOT NULL, 
	completed_at INTEGER, 
	error TEXT, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (amount > 0), 
	FOREIGN KEY(payment_id) REFERENCES payments (id), 
	FOREIGN KEY(request_id) REFERENCES return_requests (id), 
	UNIQUE (operation_key), 
	UNIQUE (provider_ref)
)

;


CREATE TABLE reservations (
	order_id VARCHAR(32) NOT NULL, 
	sku VARCHAR(64) NOT NULL, 
	quantity INTEGER NOT NULL, 
	kind VARCHAR(20) NOT NULL, 
	operation VARCHAR(100) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (operation, sku), 
	CHECK (quantity > 0), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(sku) REFERENCES variants (sku)
)

;


CREATE TABLE stock_movements (
	sku VARCHAR(64) NOT NULL, 
	quantity INTEGER NOT NULL, 
	damaged_quantity INTEGER NOT NULL, 
	reference VARCHAR(200) NOT NULL, 
	reason VARCHAR(200) NOT NULL, 
	actor_id VARCHAR(32), 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (sku, reference), 
	FOREIGN KEY(sku) REFERENCES variants (sku), 
	FOREIGN KEY(actor_id) REFERENCES users (id)
)

;


CREATE TABLE tracking_events (
	shipment_id VARCHAR(32) NOT NULL, 
	event_id VARCHAR(160) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	occurred_at INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(shipment_id) REFERENCES shipments (id), 
	UNIQUE (event_id)
)

;


CREATE TABLE refund_allocations (
	refund_id VARCHAR(32) NOT NULL, 
	order_line_id VARCHAR(32) NOT NULL, 
	ordinal INTEGER NOT NULL, 
	amount INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (order_line_id, ordinal), 
	CHECK (amount >= 0), 
	FOREIGN KEY(refund_id) REFERENCES refunds (id), 
	FOREIGN KEY(order_line_id) REFERENCES order_lines (id)
)

;


CREATE TABLE return_lines (
	request_id VARCHAR(32) NOT NULL, 
	order_line_id VARCHAR(32) NOT NULL, 
	quantity INTEGER NOT NULL, 
	received INTEGER NOT NULL, 
	accepted INTEGER NOT NULL, 
	saleable INTEGER NOT NULL, 
	replacement_sku VARCHAR(64), 
	ordinals JSON NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (request_id, order_line_id), 
	CHECK (quantity > 0 AND saleable >= 0 AND saleable <= accepted AND accepted <= received AND received <= quantity), 
	FOREIGN KEY(request_id) REFERENCES return_requests (id), 
	FOREIGN KEY(order_line_id) REFERENCES order_lines (id), 
	FOREIGN KEY(replacement_sku) REFERENCES variants (sku)
)

;


CREATE TABLE exchanges (
	return_line_id VARCHAR(32) NOT NULL, 
	sku VARCHAR(64) NOT NULL, 
	quantity INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	tracking_ref VARCHAR(160), 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (return_line_id), 
	FOREIGN KEY(return_line_id) REFERENCES return_lines (id), 
	FOREIGN KEY(sku) REFERENCES variants (sku), 
	UNIQUE (tracking_ref)
)

;


CREATE TABLE inspections (
	return_line_id VARCHAR(32) NOT NULL, 
	receipt_ref VARCHAR(160) NOT NULL, 
	received INTEGER NOT NULL, 
	accepted INTEGER NOT NULL, 
	saleable INTEGER NOT NULL, 
	id VARCHAR(32) NOT NULL, 
	created_at INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (return_line_id, receipt_ref), 
	FOREIGN KEY(return_line_id) REFERENCES return_lines (id)
)

;

CREATE INDEX ix_login_attempts_key ON login_attempts (key);

CREATE UNIQUE INDEX ix_users_email ON users (email);

CREATE INDEX ix_addresses_user_id ON addresses (user_id);

CREATE INDEX ix_notifications_user_id ON notifications (user_id);

CREATE INDEX ix_orders_status ON orders (status);

CREATE INDEX ix_orders_user_id ON orders (user_id);

CREATE INDEX ix_sessions_user_id ON sessions (user_id);

CREATE INDEX ix_payments_order_id ON payments (order_id);

CREATE INDEX ix_return_requests_order_id ON return_requests (order_id);

CREATE INDEX ix_variants_product_id ON variants (product_id);

CREATE INDEX ix_cart_lines_user_id ON cart_lines (user_id);

CREATE INDEX ix_order_lines_order_id ON order_lines (order_id);

CREATE INDEX ix_refunds_payment_id ON refunds (payment_id);

CREATE INDEX ix_reservations_order_id ON reservations (order_id);

CREATE INDEX ix_return_lines_request_id ON return_lines (request_id);