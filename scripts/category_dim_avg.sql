-- 品类六维均值预计算表（由 scripts/build_category_dims.py 生成 CSV，再导入）
CREATE TABLE IF NOT EXISTS category_dim_avg(
  category_id BIGINT NOT NULL,
  code VARCHAR(24) NOT NULL,
  avg_score DOUBLE NOT NULL,
  n INT NOT NULL,
  PRIMARY KEY(category_id, code)
);
