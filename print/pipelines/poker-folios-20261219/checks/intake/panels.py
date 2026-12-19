# Text runs left to right on the two upright sides. Keys = section, title, blocks.
grids={
 'match':[('Type','Word'),('NOUN','EARTH'),('VERB','BUILD'),('ADJECTIVE','MIGHTY'),('NAME','SETH'),('TITLE','KEEPER')],
 'cost':[('Rarity','Pay','Held'),('Common','0','−1'),('Uncommon','0','−1'),('Rare','1','−2'),('Glorious','2','−3')],
 'lot':[('Words','Page','Letters'),('5','8','1 / 2'),('6','10','1 / 2'),('7','14','2 / 3')],
 'zones':[('Shared areas','Position'),('Tower','Face down'),('Sheol','Face up'),('Resolve','Set aside')],
 'goal':[('Game','Chapters'),('Quick','3'),('Standard','6'),('Epic','12')]
}
A=[
 (2,'First Chapter','Learn the game  •  2–6 players'),
 ('BEGIN','Set the table',[
 'Match Words to Lots to score. Each round is a Chapter. Pick 3 for Quick, 6 for Standard or 12 for Epic. Highest total wins.',
 '+90 Words  ·  30 Lots',
 'Shuffle Words face down as the Tower. Turn one up to start Sheol, the discard pile. Deal seven private Words each. For 7+ players, double only the Words before shuffling.',
 'Shuffle Lots separately. Turn one up in the middle as the Chapter Lot. Deal one face up to each player as their Portion.',
 'Pick a starter. Play clockwise. Use a pencil to track totals, Letters, Wreaths, Portion uses and Redeem debts. Start at zero.']),
 ('MATCH','Read a Lot',[
 'Each Lot needs exactly 5, 6 or 7 Words. Here is a complete set for Pentateuch.',
 '=match',
 'Once per set, a TITLE can fill a NOUN or NAME. Say which. A second TITLE can still fill its own slot. Neither can be a VERB or ADJECTIVE.',
 'Group like types. “Another” means a different type. ANY is open. Creation takes all five types plus a same-type pair.']),
 ('TRY A TURN','Keep BUILD?',[
 '@2,134',
 'Pentateuch is in the middle. Hold EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE. No Letters yet.',
 'Reveal BUILD. It’s the VERB you need. Pass to keep it and draw ELDER. Skip Activate.',
 'Record the five in panel 03 as a Page. It’s worth 8 points, plus 2 for the first Page. Discard GRACE to avoid losing 3. Offer it for Redeem with 3+ players.',
 '!9 in hand − 5 played − 1 discarded = 3',
 'Turn over for the four steps.']),
 ('YOUR TURN    /    1','Reveal',[
 'Owe a Redeem discard? Pay it before revealing. Show the top Word of the Tower. Choose one.',
 '+Use the ability',
 'Spend no Letters. Pay the Word’s costs (II, 02). Resolve it as in step 2. You don’t keep the Word or get the extra draw.',
 '+Pass and keep both',
 'Take that Word and draw one more. Neither activates now. You can still use either in step 2.',
 'If you use BUILD instead, reveal four. Take one matching a type on your Portion if able. Put the rest back on top.']),
 ('YOUR TURN    /    2','Activate',[
 'You may use a Word from hand for one Letter plus its costs. Repeat while you can pay.',
 '+For either activation',
 'Set the Word and its printed payment aside in Resolve, out of reach. Follow its ability in order, then move both to Sheol unless the card says otherwise.',
 '@63,134',
 '+Who draws on CANAAN?',
 'You choose another player. They show a Word and keep it. You draw two. If you each had seven when the effect began, you now have nine. They still have seven.']),
 ('YOUR TURN    /    3','Record',[
 'Show an exact set from hand for any face-up Lot. Pay nothing, even for Rares. Don’t use the set’s abilities. Repeat with fresh sets.',
 '+Shared Chapter Lot',
 'Keep the set face up as a Page. There’s no limit. The first Page of the Chapter earns its maker the Record Wreath.',
 '+Anyone’s Portion',
 'Send the set to Sheol for Letters instead of a Page. Spend them on later turns. See II, 03.',
 'Each Portion pays each player once per Chapter. A trade or replacement resets that Portion for everyone.']),
 ('YOUR TURN    /    4','End',[
 'Discard one Word to Sheol if able. With 3+ players, say its name and offer it for Redeem before checking your hand.',
 '+Redeem once per Chapter',
 'Only this normal End discard is up for grabs. Ask the next player, then go clockwise. The first eligible opponent to accept takes it into hand. Mark used and owed.',
 'Before their next Reveal, they discard one. Nobody can claim it. Clear only the debt.',
 '+Is your hand empty?',
 'Yes? Take the Empty Wreath and go to Grace (II, 04). Otherwise play passes clockwise.'])
]
from table import B
