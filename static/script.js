/* ================= GPA → GRADE ================= */
function gpaToGrade(gpa) {
  if (gpa === 5) return "A+";
  if (gpa === 4) return "A";
  if (gpa === 3.5) return "A-";
  if (gpa === 3) return "B";
  if (gpa === 2) return "C";
  if (gpa === 1) return "D";
  return "F";
}

/* ================= SAFE NUMBER ================= */
function safeNum(v) {
  if (v === undefined || v === null || isNaN(v)) return 0;
  return Number(v);
}

/* ================= LOAD RESULT ================= */
function loadResult() {
  const className = document.getElementById("className").value;
  const sectionName = document.getElementById("sectionName").value;
  const studentId = document.getElementById("studentId").value;

  if (!className || !sectionName || !studentId) {
    alert("Class, Section এবং ID দিন");
    return;
  }

  fetch(
    `/api/student-result?class=${encodeURIComponent(
      className
    )}&section=${encodeURIComponent(sectionName)}&id=${studentId}`
  )
    .then((res) => res.json())
    .then((data) => {
      if (data.error) {
        alert(data.error);
        return;
      }

      /* ================= STUDENT INFO ================= */
      document.getElementById("sName").innerText = data.student.Name;
      document.getElementById("sClass").innerText = data.student.Class;
      document.getElementById("sSection").innerText = data.student.Section;
      document.getElementById("sRoll").innerText = data.student.Roll;
      document.getElementById("sID").innerText = data.student.ID;

      /* Publication Year */
      document.getElementById("pubYear").innerText = data.publication_year;

      document.getElementById("passSubject").innerText = data.pass_subject;
      document.getElementById("failSubject").innerText = data.fail_subject;

      const stuStatus = document.getElementById("studentStatus");
      stuStatus.innerText = data.status;
      stuStatus.classList.remove("pass", "fail");
      stuStatus.classList.add(data.status === "PASSED" ? "pass" : "fail");

      /* ================= CLEAR OLD DATA ================= */
      document.getElementById("combinedExamBody").innerHTML = "";
      document.getElementById("finalResultBody").innerHTML = "";

      let mid1Total = 0;
      let sem1Total = 0;
      let mid2Total = 0;
      let sem2Total = 0;

      /* ================= ✅ POPULATE COMBINED TABLE ================= */
      for (let subject in data.subjects) {
        const s = data.subjects[subject];

        const fm = safeNum(s.firstMid);
        const fs = safeNum(s.firstSemester);
        const sm = safeNum(s.secondMid);
        const ss = safeNum(s.secondSemester);

        const fmG = safeNum(s.firstMidGPA);
        const fsG = safeNum(s.firstSemesterGPA);
        const smG = safeNum(s.secondMidGPA);
        const ssG = safeNum(s.secondSemesterGPA);

        // Add to combined table
        document.getElementById("combinedExamBody").innerHTML += `
          <tr>
            <td style="text-align:left">${subject}</td>
            <td>${fm}</td>
            <td>${gpaToGrade(fmG)}</td>
            <td>${fmG}</td>
            <td>${fs}</td>
            <td>${gpaToGrade(fsG)}</td>
            <td>${fsG}</td>
            <td>${sm}</td>
            <td>${gpaToGrade(smG)}</td>
            <td>${smG}</td>
            <td>${ss}</td>
            <td>${gpaToGrade(ssG)}</td>
            <td>${ssG}</td>
          </tr>`;

        mid1Total += fm;
        sem1Total += fs;
        mid2Total += sm;
        sem2Total += ss;

        // Add to final result table
        document.getElementById("finalResultBody").innerHTML += `
          <tr>
            <td style="text-align:left">${subject}</td>
            <td>${s.final_mark} / ${s.max_mark}</td>
            <td>${s.grade}</td>
            <td>${s.gpa}</td>
          </tr>`;
      }

      /* ================= TOTALS ================= */
      document.getElementById("mid1Total").innerText = mid1Total;
      document.getElementById("sem1Total").innerText = sem1Total;
      document.getElementById("mid2Total").innerText = mid2Total;
      document.getElementById("sem2Total").innerText = sem2Total;

      document.getElementById("totalAvg").innerText = data.totalMarks;
      document.getElementById("finalGPA").innerText = data.avg_gpa;
      document.getElementById("finalComment").innerText = data.comment;

      /* ================= MERIT ================= */
      loadMerit(className, sectionName, studentId);
    })
    .catch((err) => {
      console.error(err);
      alert("Server error");
    });
}

/* ================= LOAD MERIT ================= */
function loadMerit(className, sectionName, studentId) {
  fetch(
    `/api/merit-list?class=${encodeURIComponent(
      className
    )}&section=${encodeURIComponent(sectionName)}`
  )
    .then((res) => res.json())
    .then((data) => {
      const list = data.merit_list || data;
      const found = list.find((s) => Number(s.ID) === Number(studentId));

      document.getElementById("studentMerit").innerText = found
        ? found.merit
        : "-";
    })
    .catch(() => {
      document.getElementById("studentMerit").innerText = "-";
    });
}
