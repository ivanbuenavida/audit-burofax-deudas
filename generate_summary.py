import os
import re
import subprocess
import json

def extract_pdf_data(pdf_path):
    # Use -layout to preserve table structure
    result = subprocess.run(['pdftotext', '-layout', pdf_path, '-'], capture_output=True, text=True)
    text = result.stdout
    
    # Extract property name
    prop_match = re.search(r'Propiedad:\s+(.*)', text)
    property_name = prop_match.group(1).strip() if prop_match else "Unknown"
    
    # Find all table-like entries for multi-unit PDFs
    # We look for lines ending with numbers and then the summary table at the end
    
    # Summary values at the end of the document
    base_match = re.search(r'Total \.\.\.\s+([\d\.,]+)', text)
    recargo_10_match = re.search(r'10% recargo \.\.\.\s+([\d\.,]+)', text)
    total_con_recargo_match = re.search(r'Total con recargo \.\.\.\s+([\d\.,]+)', text)
    
    base = base_match.group(1).replace('.', '').replace(',', '.') if base_match else None
    surcharge = recargo_10_match.group(1).replace('.', '').replace(',', '.') if recargo_10_match else None
    total = total_con_recargo_match.group(1).replace('.', '').replace(',', '.') if total_con_recargo_match else None
    
    # Multiple units in one PDF case:
    # We might need to handle cases like "Local 2.2" and "Local 2.3" in the same file.
    # The summary table usually sums them up if they are in the same block, 
    # OR we have multiple summary tables.
    
    # Let's count occurrences of "Total con recargo"
    totals_found = re.findall(r'Total con recargo \.\.\.\s+([\d\.,]+)', text)
    bases_found = re.findall(r'Total \.\.\.\s+([\d\.,]+)', text)
    surcharges_found = re.findall(r'10% recargo \.\.\.\s+([\d\.,]+)', text)
    
    # If multiple properties are listed, they might have their own small tables OR a combined one.
    # Actually, the user's manual check suggested multiple tables in some files.
    
    entries = []
    if len(totals_found) > 1:
        # Try to find property names for each block or just associate them sequentially
        # For simplicity, if multiple tables exist, we'll try to find unit numbers near them.
        for i in range(len(totals_found)):
            entries.append({
                "property": f"{property_name} (Item {i+1})",
                "base": bases_found[i].replace('.', '').replace(',', '.') if i < len(bases_found) else None,
                "surcharge": surcharges_found[i].replace('.', '').replace(',', '.') if i < len(surcharges_found) else None,
                "total_pdf": totals_found[i].replace('.', '').replace(',', '.') if i < len(totals_found) else None
            })
    else:
        entries.append({
            "property": property_name,
            "base": base,
            "surcharge": surcharge,
            "total_pdf": total
        })
        
    return entries

def main():
    directory = "/home/ivan/Descargas/Justificantes burofax"
    pdfs = sorted([f for f in os.listdir(directory) if f.endswith('.pdf')])
    
    summary = []
    
    for pdf in pdfs:
        full_path = os.path.join(directory, pdf)
        try:
            entries = extract_pdf_data(full_path)
            for entry in entries:
                base_f = float(entry["base"]) if entry["base"] else 0.0
                total_pdf_f = float(entry["total_pdf"]) if entry["total_pdf"] else 0.0
                
                exp_10 = round(base_f * 1.1, 2)
                exp_10_plus_b = round(base_f * 1.1 + 10.98, 2)
                
                # Compare to see what they did
                if abs(total_pdf_f - exp_10_plus_b) < 0.05:
                    mode = "Base + 10% + Burofax (10.98)"
                elif abs(total_pdf_f - exp_10) < 0.05:
                    mode = "Base + 10% (Sin Burofax)"
                elif abs(total_pdf_f - (base_f + 10)) < 0.05:
                    mode = "Base + 10€ (Error)"
                else:
                    mode = "Desconocido / Error Diferente"
                
                summary.append({
                    "file": pdf,
                    "prop": entry["property"],
                    "base": base_f,
                    "total_pdf": total_pdf_f,
                    "exp_10": exp_10,
                    "exp_10_b": exp_10_plus_b,
                    "mode": mode,
                    "diff": round(total_pdf_f - exp_10, 2)
                })
        except Exception as e:
            print(f"Error processing {pdf}: {e}")

    with open("/home/ivan/Descargas/Justificantes burofax/resumen_detallado_justificantes.md", "w") as f:
        f.write("# Resumen Detallado de Justificantes Burofax\n\n")
        f.write("| Archivo | Propiedad | Base | PDF Total | Cálculo Esperado (10%+Burofax) | Diferencia vs 10% | Análisis |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
        for s in summary:
            f.write(f"| {s['file']} | {s['prop']} | {s['base']:,.2f} € | {s['total_pdf']:,.2f} € | {s['exp_10_b']:,.2f} € | {s['diff']:+,.2f} € | {s['mode']} |\n")
            
    print("Summary generated successfully.")

if __name__ == "__main__":
    main()
