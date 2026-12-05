// The notes app's front-end script: lists your notes on the page.
fetch("/notes")
  .then((r) => r.json())
  .then((notes) => {
    const list = document.getElementById("notes");
    for (const n of notes) {
      const li = document.createElement("li");
      li.textContent = n.title;
      list.appendChild(li);
    }
  });
