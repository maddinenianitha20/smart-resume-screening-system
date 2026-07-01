const form = document.getElementById("screen-form");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  statusEl.textContent = "Screening resumes... this may take a few seconds.";
  resultsEl.innerHTML = "";

  const formData = new FormData(form);

  try {
    const res = await fetch("/api/screen", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();

    if (!res.ok) {
      statusEl.textContent = "Error: " + (data.error || "Something went wrong.");
      return;
    }

    statusEl.textContent = `Screened ${data.candidates.length} candidate(s) for "${data.job_title}".`;
    renderResults(data.candidates);
  } catch (err) {
    statusEl.textContent = "Network or server error: " + err.message;
  }
});

function scoreClass(score) {
  if (score >= 70) return "score-high";
  if (score >= 40) return "score-mid";
  return "score-low";
}

function renderResults(candidates) {
  if (!candidates.length) {
    resultsEl.innerHTML = '<p class="empty-state">No candidates found.</p>';
    return;
  }

  resultsEl.innerHTML = candidates
    .map(
      (c) => `
    <div class="candidate-card">
      <div class="row">
        <h3>#${c.rank} ${c.candidate_name}</h3>
        <span class="score-badge ${scoreClass(c.match_score)}">${c.match_score}% match</span>
      </div>
      <div class="candidate-meta">
        <div>📧 ${c.email}</div>
        <div>📞 ${c.phone}</div>
        <div>🧑‍💼 ${c.years_experience} yrs experience</div>
        <div>🎯 Semantic fit: ${c.semantic_score}%</div>
      </div>
      <div style="margin-top:8px;">
        ${
          c.matched_skills.length
            ? c.matched_skills.map((s) => `<span class="skill-tag">${s}</span>`).join("")
            : '<span class="skill-tag">No listed skills matched</span>'
        }
      </div>
    </div>
  `
    )
    .join("");
}
