
function setStyles(element, styles) {
    Object.assign(element.style, styles);
}

function initializeStyles() {

    setStyles(document.body, {
        margin: "0",
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        background: "#f1f5f9",
        fontFamily: "Arial, sans-serif",
        color: "#1e293b",
        padding: "20px",
        boxSizing: "border-box"
    });

    const container = document.querySelector(".container");

    setStyles(container, {
        width: "100%",
        maxWidth: "400px",
        background: "white",
        padding: "30px",
        borderRadius: "12px",
        boxShadow: "0 5px 25px rgba(0,0,0,0.08)",
        boxSizing: "border-box"
    });

    setStyles(container.querySelector("h1"), {
        textAlign: "center",
        fontSize: "23px",
        marginBottom: "25px"
    });

    container.querySelectorAll("label").forEach(label => {
        setStyles(label, {
            display: "block",
            marginTop: "15px",
            marginBottom: "7px",
            fontSize: "14px",
            fontWeight: "bold"
        });
    });

    container.querySelectorAll("input").forEach(input => {
        setStyles(input, {
            width: "100%",
            padding: "11px",
            border: "1px solid #cbd5e1",
            borderRadius: "7px",
            fontSize: "15px",
            boxSizing: "border-box"
        });
    });

    setStyles(container.querySelector("button"), {
        width: "100%",
        marginTop: "25px",
        padding: "12px",
        background: "#2563eb",
        color: "white",
        border: "none",
        borderRadius: "7px",
        fontSize: "15px",
        fontWeight: "bold",
        cursor: "pointer"
    });

    const resultSection = document.getElementById("resultSection");

    setStyles(resultSection, {
        marginTop: "25px",
        padding: "15px",
        background: "#f8fafc",
        border: "1px solid #cbd5e1",
        borderRadius: "8px"
    });

    setStyles(resultSection.querySelector("h2"), {
        fontSize: "16px",
        marginTop: "0"
    });

    setStyles(document.getElementById("output"), {
        fontSize: "13px",
        whiteSpace: "pre-wrap",
        overflowWrap: "anywhere",
        lineHeight: "1.6"
    });
}


const form = document.getElementById("distanceForm");
const output = document.getElementById("output");

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const formData = new FormData(form);
    const params = new URLSearchParams(formData);

    output.textContent = "Calculating...";

    try {

        const response = await fetch(
            "http://localhost/p10/p10.php?" + params.toString()
        );

        const data = await response.json();

        output.textContent = JSON.stringify(data, null, 4);

    } catch (error) {

        output.textContent = "Error: " + error.message;

    }

});

document.addEventListener("DOMContentLoaded", initializeStyles);
