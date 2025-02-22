function load_section(section) {
    let request = new XMLHttpRequest()
    request.onload = function() {
        let content = document.querySelector(".form-main-content")
        content.innerHTML = request.responseText
        let scripts = content.querySelectorAll("script")
        for (let script of scripts) {
            let script_element = document.createElement("script")
            script_element.src = script.src
            document.head.appendChild(script_element)
            script.remove()
        }
    }
    request.open("GET", `sections/${section}`, true)
    request.send()
}

let buttons = document.querySelectorAll(".form-main-navigation-button")
for (let button of buttons) {
    button.addEventListener("click", function () { load_section(button.value) } )
}

if (document.querySelector(".form-main-content").children.length == 0)
    load_section("general")