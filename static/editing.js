let form = document.getElementById("form")
let textQuestion = document.getElementById("text-question")
let radioQuestion = document.getElementById("radio-question")
let checkboxQuestion = document.getElementById("checkbox-question")
let radioInput = document.getElementById("radio-input")
let checkboxInput = document.getElementById("checkbox-input")
let addButtonText = document.getElementById("add-button-text")
let addButtonRadio = document.getElementById("add-button-radio")
let addButtonCheckbox = document.getElementById("add-button-checkbox")
let sendButton = document.getElementById("send-button")

function addTextQuestion() {
  /** @type{HTMLElement} */
  let question = textQuestion.content.cloneNode(true).children[0]
  let delButton = question.querySelector("#del-button")
  question.type = "text"

  function delQuestion() {
    question.remove()
  }

  delButton.addEventListener("click", delQuestion)

  form.appendChild(question)
}

addButtonText.addEventListener("click", addTextQuestion)

function addRadioQuestion() {
  /** @type{HTMLElement} */
  let question = radioQuestion.content.cloneNode(true).children[0]
  
  let delButton = question.querySelector("#del-button")
  question.type = "radio"

  function delQuestion() {
    question.remove()
  }

  delButton.addEventListener("click", delQuestion)

  let addRadioButton = question.querySelector("#add_radio")

  function addRadio() {
    let newRadioInput = radioInput.content.cloneNode(true).children[0]
    let radioForm = question.querySelector("#radio-form")
    radioForm.appendChild(newRadioInput)
  }

  addRadioButton.addEventListener("click", addRadio)

  form.appendChild(question)
}

addButtonRadio.addEventListener("click", addRadioQuestion)

function addCheckboxQuestion() {
  /** @type{HTMLElement} */
  let question = checkboxQuestion.content.cloneNode(true).children[0]
  
  let delButton = question.querySelector("#del-button")
  question.type = "checkbox"

  function delQuestion() {
    question.remove()
  }

  delButton.addEventListener("click", delQuestion)

  let addCheckboxButton = question.querySelector("#add_checkbox")

  function addCheckbox() {
    let newCheckboxInput = checkboxInput.content.cloneNode(true).children[0]
    let checkboxForm = question.querySelector("#checkbox-form")
    checkboxForm.appendChild(newCheckboxInput)
  }

  addCheckboxButton.addEventListener("click", addCheckbox)

  form.appendChild(question)

  console.log("something")
}

addButtonCheckbox.addEventListener("click", addCheckboxQuestion)

function sendForm() {
  let questions = form.children
  
  let questionList = [{"title": document.querySelector("#form-title").value, "description": document.querySelector("#form-description").value}]
  for (let q of questions) {
    if (q.type == "text") {
      questionList.push({"type": "text", "title": q.querySelector(".title").value, "is_mandatory": q.querySelector("#is_mandatory").checked})
    }
    if (q.type == "radio") {
      radioForm = q.querySelector("#radio-form")
      let opt = []
      for (let inp of radioForm.children) {
        opt.push(inp.querySelector("input").value)
      }
      questionList.push({"type": "radio", "title": q.querySelector(".title").value, "is_mandatory": q.querySelector("#is_mandatory").checked, "options": opt})
    }
    if (q.type == "checkbox") {
      checkboxForm = q.querySelector("#checkbox-form")
      let opt = []
      for (let inp of checkboxForm.children) {
        opt.push(inp.querySelector("input").value)
      }
      questionList.push({"type": "checkbox", "title": q.querySelector(".title").value, "is_mandatory": q.querySelector("#is_mandatory").checked, "options": opt})
    }
  }

  fetch("/editing/", {
    method: "post",
    headers: {
      'Accept': 'application/json',
      'Content-Type': 'application/json'
    },
  
    //make sure to serialize your JSON body
    body: JSON.stringify(questionList)
  })
}
sendButton.addEventListener("click", sendForm)



