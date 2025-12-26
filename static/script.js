 function updateRowColor(id, value) {
            const row = document.getElementById(id);
            if (!row) return;
            if (value > 0) {
                row.classList.remove('table-danger');
                row.classList.add('table-success');
            } else {
                row.classList.remove('table-success');
                row.classList.add('table-danger');
            }
        }

function calc() {
               let hourly = parseFloat(document.getElementById("hourly").value.replace(",", ".")) || 0;
    let hours = parseFloat(document.getElementById("hours").value.replace(",", ".")) || 0;

       // Calculations
    let bruto = hourly * hours;
    let dd = bruto * 0.2359;
    let vsaoi_dn = bruto * 0.105;
    let vsaio = dd + vsaoi_dn;
    let iin = (bruto - vsaoi_dn) * 0.255;
    let rn = 0.36;
    let neto = bruto - vsaoi_dn - iin;
    let employerCosts = bruto + dd + rn;

    // Update input fields dynamically
    document.getElementById("bruto").value = bruto.toFixed(2);
    document.getElementById("dd").value = dd.toFixed(2);
    document.getElementById("vsaoi_dn").value = vsaoi_dn.toFixed(2);
    document.getElementById("vsaio").value = vsaio.toFixed(2);
    document.getElementById("iin").value = iin.toFixed(2);
    document.getElementById("rn").value = rn.toFixed(2);
    document.getElementById("neto").value = neto.toFixed(2);
    document.getElementById("employerCosts").value = employerCosts.toFixed(2);

    // Update hidden PDF/CSV fields
    document.getElementById("pdf_hourly").value = hourly.toFixed(2);
    document.getElementById("pdf_hours").value = hours.toFixed(2);
    document.getElementById("pdf_bruto").value = bruto.toFixed(2);
    document.getElementById("pdf_dd").value = dd.toFixed(2);
    document.getElementById("pdf_vsaoi_dn").value = vsaoi_dn.toFixed(2);
    document.getElementById("pdf_vsaio").value = vsaio.toFixed(2);
    document.getElementById("pdf_iin").value = iin.toFixed(2);
    document.getElementById("pdf_rn").value = rn.toFixed(2);
    document.getElementById("pdf_neto").value = neto.toFixed(2);
    document.getElementById("pdf_employerCosts").value = employerCosts.toFixed(2);
}
window.addEventListener("DOMContentLoaded", calc);