// =================
// Smart Shortcut or Burnout Route? - page script
// Based on the course template script (buttons that switch between visualizations).
// Hover highlights and tooltips live inside each SVG (CSS + <title>),
// so they work even when the page is opened from the local file system.


// =================
// select HTML elements

const BUTTON1 = document.getElementById("button-id1")
const BUTTON2 = document.getElementById("button-id2")
const CAPTION = document.getElementById("dv-caption")


// =================
// data of the two overview views

const VIEWS = {
    burnout: {
        file: "assets/dataviz/viz_01.svg",
        label: "Burnout risk by weekly hours of generative AI use",
        caption: "Share of students at each burnout risk level, by weekly hours of generative AI use (n = 50'000)."
    },
    retention: {
        file: "assets/dataviz/viz_02.svg",
        label: "Skill retention by weekly hours of generative AI use",
        caption: "Average skill retention score by weekly hours of generative AI use, in 2-hour groups. The band shows the middle 50% of students."
    }
}


// =================
// function: swap the visualization
// an <object> does not always reload when only its data attribute changes,
// so we replace it with a fresh copy

function show_view(view, active, inactive) {
    const old_box = document.getElementById("dv-box")
    const new_box = old_box.cloneNode(false)
    new_box.setAttribute("data", view.file)
    new_box.setAttribute("aria-label", view.label)
    old_box.replaceWith(new_box)

    CAPTION.innerText = view.caption

    active.classList.add("active")
    active.setAttribute("aria-selected", "true")
    inactive.classList.remove("active")
    inactive.setAttribute("aria-selected", "false")
}


// =================
// listeners

if (BUTTON1 && BUTTON2) {
    BUTTON1.addEventListener("click", () => show_view(VIEWS.burnout, BUTTON1, BUTTON2))
    BUTTON2.addEventListener("click", () => show_view(VIEWS.retention, BUTTON2, BUTTON1))
}
