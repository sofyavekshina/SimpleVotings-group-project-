function load_section(address) {
    let request = new XMLHttpRequest()
    request.onload = function() {
        let old_scripts = document.head.querySelectorAll(".section-script")
        for (let script of old_scripts)
            script.remove()

        let content = document.querySelector(".form-main-content")
        content.innerHTML = request.responseText
        let new_scripts = content.querySelectorAll("script")
        for (let script of new_scripts) {
            let script_element = document.createElement("script")
            if (script.src)
                script_element.src = script.src
            else
                script_element.innerHTML = script.innerHTML
            script_element.classList.add("section-script")
            document.head.appendChild(script_element)
            script.remove()
        }
    }
    request.open("GET", address, true)
    request.send()
}

let buttons = document.querySelectorAll(".form-main-navigation-button")
for (let button of buttons)
    button.addEventListener("click", function() { load_section(`sections/${button.value}`) } )

if (document.querySelector(".form-main-content").children.length == 0)
    load_section("sections/general")