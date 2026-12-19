# Folded outside panels 01 and 04. Turn the open sheet like a book to read 05–08.
grids={
 'match':[('Type','Example Word'),('NOUN','EARTH'),('VERB','BUILD'),('ADJECTIVE','MIGHTY'),('NAME','SETH'),('TITLE','KEEPER')],
 'cost':[('Rarity','Pay','Held'),('Common','0','−1'),('Uncommon','0','−1'),('Rare','1','−2'),('Glorious','2','−3')],
 'lot':[('Set size','Page','Letters'),('5 Words','8','1 / 2'),('6 Words','10','1 / 2'),('7 Words','14','2 / 3')]
}
A=[
 (2,'First Chapter','Learn to play   •   2–6 players'),
 ('BEGIN','Set the table',[
 'A Lot is a recipe. Match it with Words from your hand to score points or earn Letters. Highest total wins.',
 '+Choose a length',
 'Play 3 Chapters for Quick, 6 for Standard or 12 for Epic.',
 '+90 Words and 30 Lots',
 'Shuffle the Words face down to make the Tower. Turn the top Word face up to start Sheol, the discard pile.',
 'Shuffle the Lots. Turn one face up in the middle as the Chapter Lot. Deal one face up to each player as their Portion. Deal seven private Words each.',
 'Pool the 46 Letter coins and both Wreaths. Start at zero. Track scores, Portion uses and Redeem on paper. Pick a starter and play clockwise.']),
 ('MATCH','Read a Lot',[
 'Count the types on the Lot. Find exactly that many of each in your hand. A set takes 5, 6 or 7 Words.',
 '+Example only  ·  Pentateuch',
 'This Lot takes one of each type.',
 '=match',
 'Once per set, a TITLE can stand for a NOUN or NAME. Say which. Another TITLE can fill its own slot. Neither can replace a VERB or ADJECTIVE.',
 '“Another” means a different type. ANY is open. Creation needs all five types plus two more of one type.']),
 ('TRY A TURN','Play your hand',[
 'Check your hand against the middle Lot and all Portions. Keep it private.',
 '+1   Reveal',
 'Show the top Word. Pass to keep it and draw one more. Or pay its costs to use its ability instead (05).',
 '+2   Activate if you like',
 'You need a Letter plus costs to use a Word from hand. You can skip this.',
 '+3   Record a match',
 'For the middle Lot, lay a full set face up as a Page. For a Portion you haven’t used, send the set to Sheol for Letters. Use each Word once.',
 'One short? Save those matches. No set? Keep types that fit several Lots. You may skip Record.',
 '+4   End',
 'Discard one if able. With 3+ players, offer it for Redeem. Empty? See End (08).']),
 ('YOUR TURN   /   1','Reveal',[
 'If you owe a Redeem discard, pay it first. Show the top Word of the Tower. Choose one path.',
 '+Pass and keep both',
 'Take the revealed Word and draw one more. Neither ability fires now. You can use either in step 2.',
 '+Use the revealed ability',
 'Pay the printed cost and any costs in the text. Spend no Letter. Resolve it as in step 2. You get neither the Word nor the extra draw.',
 '@2,156',
 '+Example  ·  BUILD',
 'If you use BUILD, reveal four. Take one whose type appears on your own Portion if you can. Put the rest back on top.']),
 ('YOUR TURN   /   2','Activate',[
 'You may use a Word from your hand. Pay one Letter plus its costs. Repeat as often as you can pay.',
 '+For either activation',
 'Pay the printed number in other hand Words. See the green guide (II, 02).',
 'Place the active Word and its payment cards in Resolve. Nothing can take them while you follow the ability in order. Then move them to Sheol unless told otherwise.',
 '@63,152',
 '+Example  ·  CANAAN',
 'Choose another player. They show a Word and keep it. You draw two. If you both had seven as the effect began, you now have nine. They still have seven.']),
 ('YOUR TURN   /   3','Record',[
 'Show a complete set for any face-up Lot. Pay nothing and ignore abilities. You may repeat with fresh sets or stop at any time.',
 '+The shared Chapter Lot',
 'Lay each set face up in front of you as a Page. There is no limit. The first Page of the Chapter earns its maker the Record Wreath.',
 '+Anyone’s Portion',
 'Send the set to Sheol for Letters. Read the first number on the Lot for someone else’s Portion and the second for yours.',
 'Each Portion pays you once per Chapter. A trade or replacement resets it for everyone.',
 'Each coin is one Letter, whatever its symbol. Spend Letters on later turns or keep them for points (II, 04).']),
 ('YOUR TURN   /   4','End',[
 'Discard one Word to Sheol if able. With two players, skip the offer. With three or more, announce that discard and offer it for Redeem.',
 '+Redeem once each per Chapter',
 'Only the normal End discard qualifies. Ask the next player, then go clockwise. The first eligible opponent to accept takes it into hand.',
 'Mark Redeem used and one discard owed. Before their next Reveal they discard one to Sheol. Nobody can take that payment. Clear only the debt.',
 '+Is your hand empty now?',
 'If so, take the Empty Wreath and go to Grace (II, 03). Otherwise, the next player takes a turn.'])
]
from table import B
