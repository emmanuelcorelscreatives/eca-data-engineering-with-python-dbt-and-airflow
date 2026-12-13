-- No mutation here; confirms exact known fixture, including names and numeric values.
DO $$
BEGIN
    IF (SELECT obj_description(oid, 'pg_namespace') FROM pg_namespace WHERE nspname = 'retail_stage')
          IS DISTINCT FROM 'lesson20-synthetic-inputs'
       OR (SELECT obj_description(oid, 'pg_namespace') FROM pg_namespace WHERE nspname = 'lesson20_models')
          IS DISTINCT FROM 'lesson20-owned-models'
       OR obj_description('retail_stage.order_lines'::regclass, 'pg_class') IS DISTINCT FROM 'lesson20-synthetic-only'
       OR obj_description('retail_stage.products'::regclass, 'pg_class') IS DISTINCT FROM 'lesson20-synthetic-only' THEN
        RAISE EXCEPTION 'Wrong training schema or relation markers';
    END IF;
    IF EXISTS (
        (SELECT product_id, product_name FROM retail_stage.products
         EXCEPT SELECT * FROM (VALUES ('P10','Canvas tote'), ('P20','Notebook')) e)
        UNION ALL
        (SELECT * FROM (VALUES ('P10','Canvas tote'), ('P20','Notebook')) e
         EXCEPT SELECT product_id, product_name FROM retail_stage.products)
    ) THEN
        RAISE EXCEPTION 'Product fixture changed';
    END IF;
    IF EXISTS (
        (SELECT * FROM retail_stage.order_lines EXCEPT SELECT * FROM expected_input)
        UNION ALL
        (SELECT * FROM expected_input EXCEPT SELECT * FROM retail_stage.order_lines)
    ) THEN
        RAISE EXCEPTION 'Order-line fixture changed';
    END IF;
END $$;
