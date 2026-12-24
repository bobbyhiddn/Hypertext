# The two strips open flat. Read 1–4, then flip in your hands and read 5–8.
grids={
 'match':[('Type','Word'),('NOUN','EARTH'),('VERB','BUILD'),('ADJECTIVE','MIGHTY'),('NAME','SETH'),('TITLE','KEEPER')],
 'cost':[('Rarity','Pay','Held'),('Common','0','−1'),('Uncommon','0','−1'),('Rare','1','−2'),('Glorious','2','−3')],
 'lot':[('Words','Page','Letters'),('5','8','1 / 2'),('6','10','1 / 2'),('7','14','2 / 3')]
}
A=[
 (2,'First Chapter','Learn the game  •  2–6 players'),
 ('BEGIN','Set the table',[
 'Match Words to Lots to score. Play 3 Chapters for Quick, 6 for Standard or 12 for Epic. Highest total wins.',
 '+90 Words  ·  30 Lots',
 'Shuffle Words face down as the Tower. Flip one to start Sheol, the discard pile. For 7+ players, double just the Words before shuffling.',
 'Shuffle Lots. Flip one in the middle as the Chapter Lot. Deal one face up to each player as their Portion. Deal seven private Words each.',
 'Pick a starter. Go clockwise. Track scores, Letters, Wreaths, Portion uses and Redeem debts on paper. Start at zero.']),
 ('MATCH','Read a Lot',[
 'A Lot shows the exact 5, 6 or 7 Words to play. Here’s a match for Pentateuch.',
 '=match',
 'Once per set, a TITLE can stand for a NOUN or NAME. Say which. A second TITLE can fill its own slot. Neither can replace a VERB or ADJECTIVE.',
 '“Another” means a different type. ANY is open. Creation needs all five types plus a same-type pair.']),
 ('TRY A TURN','Keep BUILD?',[
 '@2,130',
 'Your hand is EARTH, MIGHTY, SETH, KEEPER, STONE, HIGH and GRACE. Pentateuch is in the middle.',
 'Reveal BUILD. It’s your missing VERB. Pass to keep it and draw ELDER. You have no Letters. Skip Activate.',
 'Record the five in panel 03 as a Page. It’s worth 8 plus 2 for the first Page. Discard GRACE to avoid losing 3. Offer it for Redeem with 3+ players.',
 '!9 in hand − 5 played − 1 discarded = 3',
 'Turn over for the four steps.']),
 ('YOUR TURN    /    1','Reveal',[
 'Owe a Redeem discard? Pay it first. Show the top Word of the Tower. Choose one path.',
 '+Use its ability',
 'Pay its costs (II, 02) but no Letter. Resolve it as in step 2. You don’t keep it or get the extra draw.',
 '+Pass and keep both',
 'Take that Word and draw one more. Neither activates now. You can use either in step 2.',
 'If you use BUILD instead of passing, reveal four. Take one matching a type on your Portion if able. Put the rest back on top.']),
 ('YOUR TURN    /    2','Activate',[
 'You may use a Word from hand for one Letter plus its costs. Repeat while you can pay.',
 '+For either activation',
 'Set the Word and its printed payment aside in Resolve, out of reach. Follow the ability in order. Move both to Sheol unless told otherwise.',
 '@63,128',
 '+Who draws on CANAAN?',
 'Choose another player. They show a Word and keep it. You draw two. If you both had seven as the effect began, you now have nine. They still have seven.']),
 ('YOUR TURN    /    3','Record',[
 'Show a set from hand for any face-up Lot. Match exactly. Pay nothing, even for Rares. Skip abilities. Repeat with fresh sets.',
 '+Shared Chapter Lot',
 'Keep each set face up as a Page. No limit. The first Page of the Chapter earns its maker the Record Wreath.',
 '+Anyone’s Portion',
 'Send the set to Sheol for Letters. Spend them on later turns or save them for points (II, 04).',
 'Each Portion pays you once per Chapter. A trade or replacement resets it for everyone.']),
 ('YOUR TURN    /    4','End',[
 'Discard one Word to Sheol if able. With 3+ players, name it and offer it for Redeem. Skip the offer with two.',
 '+Redeem once each per Chapter',
 'Only the normal End discard qualifies. Ask the next player, then go clockwise. The first eligible opponent to accept takes it into hand. Mark used and owed.',
 'Before their next Reveal, they discard one to Sheol. Nobody can claim it. Clear only the debt.',
 '+Is your hand empty now?',
 'Yes? Take the Empty Wreath and go to Grace (II, 03). Otherwise play passes clockwise.'])
]
from table import B
