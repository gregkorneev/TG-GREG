/* Only the two locally authored Markdown reports are converted. */
const fs = require('node:fs')
const path = require('node:path')
const {marked}=require('marked')
const root=path.resolve(__dirname,'..')
for(const [doc,out] of [['README.md','study.html'],['REPRODUCE.md','run.html']]) {
  const sections=[]
  const body=marked.parse(fs.readFileSync(path.join(root,doc),'utf8'))
    .replaceAll('<table>','<div class="table"><table>').replaceAll('</table>','</table></div>')
    .replace(/<h2>(.*?)<\/h2>/g,(_,caption)=>{
      sections.push(caption)
      return '<h2 id="section-'+sections.length+'">'+caption+'</h2>'
    })
  const links=sections.map((t,n)=>'<a href="#section-'+(n+1)+'">'+t+'</a>').join('')
  const nav='<details class="contents"><summary>Содержание</summary>'+links+'</details>'
  const title=body.match(/<h1>(.*?)<\/h1>/)[1]
  const template='<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><link href="report/style.css" rel="stylesheet"></head><body id="top">'+
    '<header><nav class="wrap"><a class="brand" href="index.html"><i></i>DurovLab</a><a href="index.html#compare">Сверка с AE</a><a href="index.html#collection">Каталог</a>'+
    (out==='study.html'?'<a class="major" href="run.html">Как повторить ↗</a>':'<a class="major" href="study.html">Полный отчёт ↗</a>')+
    '</nav></header><article>'+body.replace('</h1>','</h1>'+nav)+'</article><footer class="wrap"><a href="#top">Наверх ↑</a><a href="index.html">Просмотрщик TGS</a> · <a href="'+doc+'">Исходник Markdown</a></footer></body></html>'
  fs.writeFileSync(path.join(root,out),template)
  console.log(out,sections.length,'sections')
}
