SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS netflix_analytics CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE netflix_analytics;
CREATE TABLE netflix (
  `show_id` VARCHAR(16) NOT NULL,
  `type` VARCHAR(10) NOT NULL,
  `title` VARCHAR(255) NOT NULL,
  `director` VARCHAR(255),
  `cast` TEXT,
  `country` VARCHAR(150),
  `date_added` DATE,
  `release_year` SMALLINT NOT NULL,
  `rating` VARCHAR(20),
  `duration` VARCHAR(20) NOT NULL,
  `listed_in` TEXT NOT NULL,
  `description` TEXT NOT NULL,
  `review_duplicate` TINYINT NOT NULL,
  `duration_value` INT NOT NULL,
  `duration_unit` VARCHAR(10) NOT NULL,
  PRIMARY KEY (show_id)
) ENGINE=InnoDB;
CREATE TABLE netflix_content_costs (
  `show_id` VARCHAR(16) NOT NULL,
  `type` VARCHAR(10) NOT NULL,
  `production_cost_million_usd` DECIMAL(12,2) NOT NULL,
  `marketing_cost_million_usd` DECIMAL(12,2) NOT NULL,
  `estimated_revenue_million_usd` DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (show_id),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
CREATE TABLE netflix_viewership (
  `show_id` VARCHAR(16) NOT NULL,
  `type` VARCHAR(10) NOT NULL,
  `release_year` SMALLINT NOT NULL,
  `total_views_millions` DECIMAL(12,2) NOT NULL,
  `avg_watch_time_minutes` DECIMAL(12,2) NOT NULL,
  `peak_region` VARCHAR(80) NOT NULL,
  PRIMARY KEY (show_id),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
CREATE TABLE show_actor (
  `show_id` VARCHAR(16) NOT NULL,
  `actor` VARCHAR(150) NOT NULL,
  PRIMARY KEY (show_id, actor),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
CREATE TABLE show_country (
  `show_id` VARCHAR(16) NOT NULL,
  `country` VARCHAR(150) NOT NULL,
  PRIMARY KEY (show_id, country),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
CREATE TABLE show_director (
  `show_id` VARCHAR(16) NOT NULL,
  `director` VARCHAR(255) NOT NULL,
  PRIMARY KEY (show_id, director),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
CREATE TABLE show_genre (
  `show_id` VARCHAR(16) NOT NULL,
  `genre` VARCHAR(80) NOT NULL,
  PRIMARY KEY (show_id, genre),
  FOREIGN KEY (show_id) REFERENCES netflix(show_id)
) ENGINE=InnoDB;
