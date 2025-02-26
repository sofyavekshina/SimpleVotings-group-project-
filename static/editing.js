let form = document.getElementById("form")
let textQuestion = document.getElementById("text-question")
let addButton = document.getElementById("add-button")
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

addButton.addEventListener("click", addTextQuestion)

function sendForm() {
  let questions = form.children
  
  let questionList = [{"title": document.querySelector("#form-title").value, "description": document.querySelector("#form-description").value}]
  for (let q of questions) {
    if (q.type == "text") {
      questionList.push({"type": "text", "title": q.querySelector(".title").value, "is_mandatory": q.querySelector("#is_mandatory").checked})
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



