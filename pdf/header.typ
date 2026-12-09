// Shared styling for the PDF versions of the user manuals.
#show link: set text(fill: rgb("#1f6fa8"))
#set page(footer: context [
  #set text(size: 8pt, fill: luma(110))
  WhalePi — whalepi.github.io/whalepiwebsite
  #h(1fr)
  #counter(page).display()
])
