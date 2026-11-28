-- MediaStudio Pro Database Schema
CREATE TABLE IF NOT EXISTS posts (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    tags TEXT DEFAULT '[]',
    video_path TEXT DEFAULT '',
    thumbnail_path TEXT DEFAULT '',
    platforms TEXT DEFAULT '["youtube", "facebook"]',
    privacy TEXT DEFAULT 'public',
    publish_mode TEXT DEFAULT 'scheduled',
    scheduled_time TEXT DEFAULT '',
    scheduled_epoch INTEGER,
    status TEXT DEFAULT 'draft', -- draft, scheduled, publishing, published, failed
    results TEXT DEFAULT '{}',
    created_at INTEGER,
    updated_at INTEGER,
    published_at INTEGER,
    last_error TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS media_assets (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_type TEXT DEFAULT 'video', -- video, image
    size_mb REAL DEFAULT 0,
    duration TEXT DEFAULT '',
    resolution TEXT DEFAULT '',
    thumbnail_path TEXT DEFAULT '',
    source TEXT DEFAULT 'download', -- download, upload, extracted
    created_at INTEGER
);

CREATE TABLE IF NOT EXISTS notifications (
    id TEXT PRIMARY KEY,
    type TEXT DEFAULT 'info', -- success, info, warning, error
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    link TEXT DEFAULT '',
    is_read INTEGER DEFAULT 0,
    created_at INTEGER
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_posts_status ON posts(status);
CREATE INDEX IF NOT EXISTS idx_posts_scheduled_epoch ON posts(scheduled_epoch);
CREATE INDEX IF NOT EXISTS idx_media_file_type ON media_assets(file_type);
CREATE INDEX IF NOT EXISTS idx_notifications_created ON notifications(created_at DESC);

CREATE TABLE IF NOT EXISTS video_metadata (
    file_path TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    title TEXT DEFAULT '',
    description TEXT DEFAULT '',
    tags TEXT DEFAULT '[]',
    source_url TEXT DEFAULT '',
    thumbnail_url TEXT DEFAULT '',
    duration TEXT DEFAULT '',
    created_at INTEGER
);
