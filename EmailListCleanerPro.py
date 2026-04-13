import pandas as pd

# ----------------------------
# Files
# ----------------------------
INPUT_FILE = "input_emails.xlsx"
BOUNCED_FILE = "Bounced_Highlighted.xlsx"
OUTPUT_FILE = "input_emails_cleaned.xlsx"

# ----------------------------
# Helpers
# ----------------------------
def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    # trim spaces, make lowercase, collapse multiple spaces to single
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.replace("\ufeff", "", regex=False)   # remove BOM if present
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
    )
    return df

def find_email_column(df: pd.DataFrame) -> str:
    """
    Try to locate an email column even if it's named differently.
    Priority:
      1) exact 'email'
      2) common variants
      3) any column containing both 'mail' or 'email'
    """
    cols = df.columns.tolist()

    # 1) exact
    if "email" in cols:
        return "email"

    # 2) common variants
    candidates = [
        "e-mail", "email address", "emailid", "email id", "mail", "mail id",
        "email_address", "e mail", "emailaddress"
    ]
    for c in candidates:
        if c in cols:
            return c

    # 3) fuzzy contains
    for c in cols:
        if "email" in c or "mail" in c:
            return c

    raise KeyError(
        "Could not find an email column. Available columns are: "
        + ", ".join(cols)
    )

def clean_email_series(s: pd.Series) -> pd.Series:
    # convert to string, strip, lowercase, and turn empty/'nan' into NA
    s = s.astype(str).str.strip().str.lower()
    s = s.replace({"": pd.NA, "nan": pd.NA, "none": pd.NA})
    return s

# ----------------------------
# Main
# ----------------------------
def main():
    # Read files
    df_input = pd.read_excel(INPUT_FILE)
    df_bounced = pd.read_excel(BOUNCED_FILE)

    # Normalize column names
    df_input = normalize_columns(df_input)
    df_bounced = normalize_columns(df_bounced)

    # Detect email column in each file (can be different names)
    input_email_col = find_email_column(df_input)
    bounced_email_col = find_email_column(df_bounced)

    # Clean emails
    df_input[input_email_col] = clean_email_series(df_input[input_email_col])
    df_bounced[bounced_email_col] = clean_email_series(df_bounced[bounced_email_col])

    # Drop blank emails in bounced list (optional but safer)
    bounced_set = set(df_bounced[bounced_email_col].dropna().unique())

    # Filter out input rows whose email exists in bounced list
    cleaned_df = df_input[~df_input[input_email_col].isin(bounced_set)].copy()

    # Save
    cleaned_df.to_excel(OUTPUT_FILE, index=False)

    # Summary
    removed = len(df_input) - len(cleaned_df)
    print("Done")
    print(f"Input rows:      {len(df_input)}")
    print(f"Removed rows:    {removed}")
    print(f"Remaining rows:  {len(cleaned_df)}")
    print(f"Saved as:        {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
