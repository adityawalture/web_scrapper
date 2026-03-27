import pandas as pd

def export_to_excel(universities, courses):
    output_path = "data/output.xlsx"
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        universities.to_excel(writer, sheet_name="Universities", index=False)
        courses.to_excel(writer, sheet_name="Courses", index=False)
    print(f"Data exported successfully to {output_path}")