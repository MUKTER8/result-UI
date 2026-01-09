let fullMeritData = [];

/* ================= LOAD MERIT ================= */
function loadMerit() {
  const className = document.getElementById("className").value;
  const sectionName = document.getElementById("sectionName").value;

  if (!className || !sectionName) {
    alert("Class এবং Section নির্বাচন করুন");
    return;
  }

  fetch(
    `/api/merit-list?class=${encodeURIComponent(
      className
    )}&section=${encodeURIComponent(sectionName)}`
  )
    .then((res) => res.json())
    .then((data) => {
      if (data.error) {
        alert(data.error);
        return;
      }

      // ✅ Handle new response format with merit_list array
      fullMeritData = data.merit_list || data;

      document.getElementById(
        "printClass"
      ).innerText = `${className} | Section : ${sectionName}`;

      /* ✅ PUBLICATION YEAR */
      if (data.publication_year) {
        document.getElementById("pubYear").innerText = data.publication_year;
      }

      renderMeritTable(fullMeritData);
    })
    .catch(() => alert("Merit load failed"));
}

/* ================= RENDER TABLE ================= */
function renderMeritTable(data) {
  const body = document.getElementById("meritBody");
  body.innerHTML = "";

  let pass = 0,
    fail = 0;

  if (!data.length) {
    body.innerHTML = `<tr><td colspan="9">No data found</td></tr>`;
    document.getElementById("totalStudent").innerText = 0;
    document.getElementById("totalPass").innerText = 0;
    document.getElementById("totalFail").innerText = 0;
    return;
  }

  data.forEach((s) => {
    if (s.status === "PASSED") pass++;
    else fail++;

    body.innerHTML += `
      <tr class="${s.status === "FAILED" ? "fail" : ""}">
        <td>${s.merit}</td>
        <td>${s.ID}</td>
        <td>${s.Roll}</td>
        <td style="text-align:left">${s.Name}</td>
        <td>${s.total_marks}</td>
        <td>${s.average}</td>
        <td>${s.status}</td>
        <td>${s.pass_subject}</td>
        <td>${s.fail_subject}</td>
      </tr>`;
  });

  document.getElementById("totalStudent").innerText = data.length;
  document.getElementById("totalPass").innerText = pass;
  document.getElementById("totalFail").innerText = fail;
}

/* ================= LIVE ID SEARCH ================= */
document.getElementById("searchId").addEventListener("input", function () {
  const id = this.value.trim();

  if (!id) {
    renderMeritTable(fullMeritData);
    return;
  }

  renderMeritTable(fullMeritData.filter((s) => String(s.ID).includes(id)));
});
