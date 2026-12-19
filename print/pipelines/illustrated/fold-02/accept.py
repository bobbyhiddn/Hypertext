"""Semantics checked on the imposed guide alongside press.py text equality."""
from checks import *
def verify(book):
 assert len(book)==32
 anchors={
 'I-01':['2–6 players','OPEN FLAT'],
 'I-02':['Quick 3 Chapters Standard 6 Chapters Epic 12 Chapters','Match all 5, 6 or 7 slots'],
 'I-03':['90 Words','Tower down Sheol up Resolve aside','30 Lots','each player one face-up Lot'],
 'I-04':['double only the Words','seven private','clockwise','used Portions and Redeem debts'],
 'I-05':['top Word','zero Letters','top right plus written costs','No extra draw','draw one more. Neither activates now'],
 'I-06':['one Letter plus all its costs','Repeat','A pass','in Resolve','then move them to Sheol'],
 'I-07':['no costs','face up','first Page earns','Each Portion pays you once','later turns'],
 'I-08':['if able','3 or more','before checking','Empty Wreath','Grace'],
 'I-09':['EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE','VERB','No TITLE'],
 'I-10':['only VERB','keep BUILD and draw ELDER','nine Words','even with a Rare'],
 'I-11':['NOUN EARTH VERB BUILD ADJECTIVE MIGHTY NAME SETH TITLE KEEPER','8 points'],
 'I-12':['Discard GRACE','3 points','9 less 5 less 1 leaves 3','STONE, HIGH and ELDER','Never spend a Wreath'],
 'I-13':['Reveal the top four','your Portion','rest back on top','banah','oikodomeo'],
 'I-14':['BUILD, SETH and KEEPER','Keep EARTH','MIGHTY','all five','No discard','Grace follows','Use EARTH','Four in hand. No Page.'],
 'I-15':['Pass on HEAR','draw ELDER','saved Letter','activate HEAR from hand','Reveal and take MIGHTY','Look at STONE','Leave it on top'],
 'I-16':['CANAAN','In this example','shows one and keeps it','You draw two','7 to 9','7 to 7'],
 'II-01':['At the table','Turns and rulings','OPEN FLAT'],
 'II-02':['Pay debt','0 Letters','1 Letter each','Common 0 −1 Uncommon 0 −1 Rare 1 −2 Glorious 2 −3','written costs every time'],
 'II-03':['5 8 1 / 2 6 10 1 / 2 7 14 2 / 3','Visitor first, owner second','once per Chapter','replacement resets it for everyone'],
 'II-04':['After Grace','Page you kept','saved Letter 3 Each Wreath 2','Negatives count','8 + 6 + 2 − 2 = 14'],
 'II-05':['Once per match','NOUN or NAME','Never a VERB or ADJECTIVE','TITLE and NAME','both NOUNs on Hymnal','same-type pair'],
 'II-06':['Only this normal End','two players','next seat','clockwise','Once per person per Chapter','before your next Reveal','Clear only owed','Nobody may take this payment'],
 'II-07':['only the active player','one last Record','clockwise','Repeat Pages freely','Used Portions stay used','No other stages','No second Empty Wreath','both Wreaths'],
 'II-08':['EARTH','Seat 2 claims','In Grace','first Page','Seat 1 Empty Wreath 2 Seat 2 Page + Record 10','Seat 3 also gets Grace','Debt clears'],
 'II-09':['Required targets','in order','“Cannot” wins','no activation','Omit Resolve and open offers'],
 'II-10':['LORE, CONTEXT or COMPLEXITY','They choose','4 LORE each','5 Yes','3 No'],
 'II-11':['22 total CONTEXT in one of your Pages','Sheol of types in the shared Lot','22 or more LORE','discard all of it and lose its points'],
 'II-12':['waits face up','anyone’s next Page','stays in that Page','Discard COVENANT','no Letter','printed cost','cannot activate another'],
 'II-13':['one Letter and one Word','SODOM in Resolve','top five to Sheol','zero to three of just those five','bottom of the Tower','End still has'],
 'II-14':['FILLED draws one','ELDER','bottom','either way','MESSENGER names a type first','FLOOD sends all hands','Everyone draws one. You draw four more.'],
 'II-15':['Set aside the shared Lot','Return Portions','waiting cards','90 per set','Clear marks and debts','at reset','clockwise'],
 'II-16':['Only tied leaders','Matthias','seven each','unused','No Portions','First shared match wins','Skip scoring','empty hand alone cannot win']
 }
 assert set(anchors)==set(book)
 for key,row in anchors.items():
  for phrase in row: assert phrase in book[key],(key,phrase)
 return sum(map(len,anchors.values()))
if __name__=='__main__':
 print(verify(panels),'rules and layout anchors')
 for key,phrase in [('I-15','saved Letter'),('II-08','Page + Record 10'),('I-14','all five'),('II-02','Glorious 2 −3'),('II-16','First shared match wins')]:
  broken=dict(panels);broken[key]=broken[key].replace(phrase,'wrong')
  try: verify(broken)
  except AssertionError:continue
  raise AssertionError('missed change to '+phrase)
 print('Rejected five negative controls.')

