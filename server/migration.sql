\pset pager off

-- Step 1: Add new enum values to the fontfamily enum type
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'INTER';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'POPPINS';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'OUTFIT';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'SPACE_GROTESK';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'NUNITO';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'PLUS_JAKARTA_SANS';
ALTER TYPE fontfamily ADD VALUE IF NOT EXISTS 'SYSTEM_DEFAULT';

-- Step 2: Update existing users from old enum values to INTER
UPDATE "User" SET font_family = 'INTER' WHERE font_family NOT IN ('INTER', 'POPPINS', 'OUTFIT', 'SPACE_GROTESK', 'NUNITO', 'PLUS_JAKARTA_SANS', 'SYSTEM_DEFAULT');

-- Verify
SELECT font_family, count(*) FROM "User" GROUP BY font_family;
