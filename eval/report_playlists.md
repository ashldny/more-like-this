# Songs that share playlists

Made by `scripts/evaluate_playlists.py`. 12,362,020 songs in playlists: 2,272,737 different songs, 231,589 playlists (107,855 used) by 15,914 people.

## 30 typical songs

| List | Setting | Songs answered | Suggestions each | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 | 62% | 98% | 88% | 73,122 |  |
| playlist | power 0.5, 5+ people, up to 100 songs | 90% | 8.9 | 66% | 94% | 92% | 128,811 | -2.4% (-10.6% to +5.1%) |
| swapped | power 0.5, 5+ people, up to 100 songs | 100% | 9.9 | 64% | 95% | 93% | 111,866 | +2.1% (-3.3% to +7.2%) |
| both | power 0.75, 5+ people, up to 100 songs | 100% | 10.0 | 65% | 97% | 95% | 80,830 | +2.7% (+0.2% to +5.4%) |

Only the 27 songs the playlists have 5 or more suggestions for:

| List | Setting | Songs answered | Suggestions each | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 | 64% | 98% | 86% | 77,755 |  |
| playlist | power 0.5, 5+ people, up to 100 songs | 100% | 9.9 | 66% | 94% | 92% | 128,811 | +2.6% (-3.0% to +8.0%) |
| swapped | power 0.5, 5+ people, up to 100 songs | 100% | 10.0 | 67% | 95% | 92% | 128,352 | +2.7% (-2.9% to +8.2%) |
| both | power 0.75, 5+ people, up to 100 songs | 100% | 10.0 | 67% | 97% | 95% | 91,674 | +3.0% (+0.3% to +6.0%) |

## 21 off-style songs

| List | Setting | Songs answered | Suggestions each | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 | 19% | 47% | 83% | 82,360 |  |
| playlist | power 0.5, 5+ people, up to 100 songs | 57% | 5.5 | 9% | 36% | 98% | 160,258 | -13.1% (-20.4% to -6.2%) |
| swapped | power 0.5, 5+ people, up to 100 songs | 100% | 10.0 | 23% | 51% | 80% | 135,312 | +4.8% (-0.6% to +10.6%) |
| both | power 0.75, 5+ people, up to 100 songs | 100% | 10.0 | 17% | 46% | 87% | 100,087 | -1.8% (-5.0% to +0.5%) |

Only the 12 songs the playlists have 5 or more suggestions for:

| List | Setting | Songs answered | Suggestions each | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 | 15% | 40% | 83% | 122,198 |  |
| playlist | power 0.5, 5+ people, up to 100 songs | 100% | 9.7 | 9% | 36% | 98% | 160,258 | -5.4% (-12.0% to +1.3%) |
| swapped | power 0.5, 5+ people, up to 100 songs | 100% | 10.0 | 16% | 42% | 94% | 172,473 | +1.0% (-3.9% to +5.4%) |
| both | power 0.75, 5+ people, up to 100 songs | 100% | 10.0 | 12% | 40% | 90% | 160,286 | -3.2% (-8.4% to +0.9%) |

## Every setting: genre overlap

| List | Setting | Typical | Off-style |
|---|---|---|---|
| playlist | power 0.25, 2+ people, up to 100 songs | 64.6% | 8.6% |
| playlist | power 0.25, 2+ people, up to 500 songs | 63.1% | 5.2% |
| playlist | power 0.25, 3+ people, up to 100 songs | 64.9% | 8.8% |
| playlist | power 0.25, 3+ people, up to 500 songs | 63.1% | 5.6% |
| playlist | power 0.25, 5+ people, up to 100 songs | 64.0% | 8.3% |
| playlist | power 0.25, 5+ people, up to 500 songs | 63.0% | 5.6% |
| playlist | power 0.5, 2+ people, up to 100 songs | 61.3% | 9.1% |
| playlist | power 0.5, 2+ people, up to 500 songs | 65.7% | 6.2% |
| playlist | power 0.5, 3+ people, up to 100 songs | 65.3% | 9.6% |
| playlist | power 0.5, 3+ people, up to 500 songs | 65.6% | 7.0% |
| playlist | power 0.5, 5+ people, up to 100 songs | 66.4% | 9.5% |
| playlist | power 0.5, 5+ people, up to 500 songs | 65.4% | 7.6% |
| playlist | power 0.75, 2+ people, up to 100 songs | 53.9% | 8.6% |
| playlist | power 0.75, 2+ people, up to 500 songs | 51.3% | 6.9% |
| playlist | power 0.75, 3+ people, up to 100 songs | 61.5% | 10.5% |
| playlist | power 0.75, 3+ people, up to 500 songs | 58.4% | 7.8% |
| playlist | power 0.75, 5+ people, up to 100 songs | 65.2% | 11.3% |
| playlist | power 0.75, 5+ people, up to 500 songs | 60.2% | 9.7% |
| playlist | power 1.0, 2+ people, up to 100 songs | 50.3% | 9.2% |
| playlist | power 1.0, 2+ people, up to 500 songs | 47.7% | 6.3% |
| playlist | power 1.0, 3+ people, up to 100 songs | 58.4% | 11.1% |
| playlist | power 1.0, 3+ people, up to 500 songs | 53.3% | 7.4% |
| playlist | power 1.0, 5+ people, up to 100 songs | 64.6% | 11.5% |
| playlist | power 1.0, 5+ people, up to 500 songs | 54.9% | 9.1% |
| swapped | power 0.25, 2+ people, up to 100 songs | 63.0% | 24.0% |
| swapped | power 0.25, 2+ people, up to 500 songs | 61.2% | 21.9% |
| swapped | power 0.25, 3+ people, up to 100 songs | 63.0% | 23.6% |
| swapped | power 0.25, 3+ people, up to 500 songs | 61.2% | 21.9% |
| swapped | power 0.25, 5+ people, up to 100 songs | 62.3% | 23.0% |
| swapped | power 0.25, 5+ people, up to 500 songs | 61.2% | 21.9% |
| swapped | power 0.5, 2+ people, up to 100 songs | 59.8% | 24.2% |
| swapped | power 0.5, 2+ people, up to 500 songs | 63.3% | 22.3% |
| swapped | power 0.5, 3+ people, up to 100 songs | 62.9% | 24.1% |
| swapped | power 0.5, 3+ people, up to 500 songs | 63.4% | 22.8% |
| swapped | power 0.5, 5+ people, up to 100 songs | 64.2% | 23.3% |
| swapped | power 0.5, 5+ people, up to 500 songs | 63.0% | 22.7% |
| swapped | power 0.75, 2+ people, up to 100 songs | 53.4% | 25.0% |
| swapped | power 0.75, 2+ people, up to 500 songs | 51.1% | 23.7% |
| swapped | power 0.75, 3+ people, up to 100 songs | 60.0% | 23.8% |
| swapped | power 0.75, 3+ people, up to 500 songs | 57.0% | 23.0% |
| swapped | power 0.75, 5+ people, up to 100 songs | 63.4% | 23.9% |
| swapped | power 0.75, 5+ people, up to 500 songs | 58.9% | 24.1% |
| swapped | power 1.0, 2+ people, up to 100 songs | 50.2% | 25.8% |
| swapped | power 1.0, 2+ people, up to 500 songs | 47.6% | 24.9% |
| swapped | power 1.0, 3+ people, up to 100 songs | 56.9% | 24.1% |
| swapped | power 1.0, 3+ people, up to 500 songs | 53.0% | 23.4% |
| swapped | power 1.0, 5+ people, up to 100 songs | 63.1% | 24.3% |
| swapped | power 1.0, 5+ people, up to 500 songs | 54.2% | 25.3% |
| both | power 0.25, 2+ people, up to 100 songs | 63.3% | 15.4% |
| both | power 0.25, 2+ people, up to 500 songs | 61.6% | 13.7% |
| both | power 0.25, 3+ people, up to 100 songs | 63.1% | 15.3% |
| both | power 0.25, 3+ people, up to 500 songs | 61.6% | 13.7% |
| both | power 0.25, 5+ people, up to 100 songs | 63.5% | 15.2% |
| both | power 0.25, 5+ people, up to 500 songs | 61.8% | 13.7% |
| both | power 0.5, 2+ people, up to 100 songs | 60.3% | 16.9% |
| both | power 0.5, 2+ people, up to 500 songs | 62.7% | 16.0% |
| both | power 0.5, 3+ people, up to 100 songs | 63.2% | 16.3% |
| both | power 0.5, 3+ people, up to 500 songs | 63.2% | 15.6% |
| both | power 0.5, 5+ people, up to 100 songs | 64.1% | 16.2% |
| both | power 0.5, 5+ people, up to 500 songs | 62.7% | 15.7% |
| both | power 0.75, 2+ people, up to 100 songs | 58.8% | 17.7% |
| both | power 0.75, 2+ people, up to 500 songs | 58.9% | 16.3% |
| both | power 0.75, 3+ people, up to 100 songs | 62.6% | 16.9% |
| both | power 0.75, 3+ people, up to 500 songs | 60.4% | 15.5% |
| both | power 0.75, 5+ people, up to 100 songs | 64.8% | 16.7% |
| both | power 0.75, 5+ people, up to 500 songs | 61.4% | 16.7% |
| both | power 1.0, 2+ people, up to 100 songs | 56.6% | 18.2% |
| both | power 1.0, 2+ people, up to 500 songs | 56.3% | 17.0% |
| both | power 1.0, 3+ people, up to 100 songs | 61.7% | 17.2% |
| both | power 1.0, 3+ people, up to 500 songs | 59.1% | 16.8% |
| both | power 1.0, 5+ people, up to 100 songs | 64.2% | 17.3% |
| both | power 1.0, 5+ people, up to 500 songs | 60.1% | 17.2% |

## Songs rated on the rating page

People who have the song in any playlist, and how many of its rated suggestions share one with it:

- Heavy by The Marías: 0 people; 0 of 14
- All I Need to Hear by The 1975: 0 people; 0 of 18
- YUKON by Justin Bieber: 0 people; 0 of 2
- 3 Strikes by Terror Jr: 0 people; 0 of 14
- LEFT RIGHT by XG: 0 people; 0 of 14
- 365 by Charli xcx: 0 people; 0 of 14
- Ripples by beabadoobee: 0 people; 0 of 10
- I Wanna Be Yours by Arctic Monkeys: 440 people; 3 of 14
- Hold Me Down by Daniel Caesar: 0 people; 0 of 10
- ALL I WANNA DO by Jay Park: 0 people; 0 of 6
- Iris by Goo Goo Dolls: 813 people; 14 of 14

Better-rated suggestion first, all of them (11 songs, 477 pairs): now 60%, playlists 48% (50% is guessing).

Better-rated suggestion first, the ones with playlist data (2 songs, 121 pairs): now 62%, playlists 43% (50% is guessing).

## What each suggests

### Jolene by Dolly Parton (country; 424 people's playlists)

- **now** (39%): Take Me Home, Country Roads by John Denver; The Gambler by Kenny Rogers; Wild World by Yusuf; You’re So Vain by Carly Simon; Ain’t No Sunshine by Bill Withers; The Devil Went Down to Georgia by The Charlie Daniels Band; Dream a Little Dream of Me by Cass Elliot; King of the Road by Roger Miller; Son of a Preacher Man by Dusty Springfield; Crazy by Patsy Cline
- **playlist** (41%): Gonna Make You A Star by David Essex; Tears on My Pillow by Johnny Nash; Stand by Your Man by Tammy Wynette; Rose Garden by Lynn Anderson; Here You Come Again by Dolly Parton; Sylvia’s Mother by Dr. Hook & the Medicine Show; Silver Moon by Michael Nesmith; Part of the Plan by Dan Fogelberg; I Lost My Heart to a Starship Trooper by Sarah Brightman; Too Much, Too Little, Too Late by Johnny Mathis
- **swapped** (41%): Gonna Make You A Star by David Essex; Tears on My Pillow by Johnny Nash; Stand by Your Man by Tammy Wynette; Rose Garden by Lynn Anderson; Here You Come Again by Dolly Parton; Sylvia’s Mother by Dr. Hook & the Medicine Show; Silver Moon by Michael Nesmith; Part of the Plan by Dan Fogelberg; I Lost My Heart to a Starship Trooper by Sarah Brightman; Too Much, Too Little, Too Late by Johnny Mathis
- **both** (34%): Take Me Home, Country Roads by John Denver; The Gambler by Kenny Rogers; Wild World by Yusuf; Tears on My Pillow by Johnny Nash; You’re So Vain by Carly Simon; Better Get to Livin’ by Dolly Parton; Silver Moon by Michael Nesmith; Gonna Make You A Star by David Essex; Ain’t No Sunshine by Bill Withers; Part of the Plan by Dan Fogelberg

### Ring of Fire by Johnny Cash (country; 570 people's playlists)

- **now** (45%): Highwayman by The Highwaymen; Crazy by Patsy Cline; King of the Road by Roger Miller; Louie Louie by The Kingsmen; In the Still of the Night by The Five Satins; Great Balls of Fire by Jerry Lee Lewis; Sixteen Tons by Tennessee Ernie Ford; Big Iron by Marty Robbins; Take Me Home, Country Roads by John Denver; For What It’s Worth by Buffalo Springfield
- **playlist** (65%): I Walk the Line by Johnny Cash; Highwayman by Waylon Jennings; Highwayman by The Highwaymen; The Wanderer by U2; Buttons and Bows by Gene Autry; Abilene by George Hamilton IV; Wolverton Mountain by Claude King; Stand by Your Man by Tammy Wynette; Once a Day by Connie Smith; Saginaw, Michigan by Lefty Frizzell
- **swapped** (65%): I Walk the Line by Johnny Cash; Highwayman by Waylon Jennings; Highwayman by The Highwaymen; The Wanderer by U2; Buttons and Bows by Gene Autry; Abilene by George Hamilton IV; Wolverton Mountain by Claude King; Stand by Your Man by Tammy Wynette; Once a Day by Connie Smith; Saginaw, Michigan by Lefty Frizzell
- **both** (60%): Highwayman by The Highwaymen; El Paso by Marty Robbins; The Rebel Johnny Yuma by Johnny Cash; Crazy by Patsy Cline; Buttons and Bows by Gene Autry; King of the Road by Roger Miller; Highwayman by Waylon Jennings; Louie Louie by The Kingsmen; Abilene by George Hamilton IV; In the Still of the Night by The Five Satins

### Slow Burn by Kacey Musgraves (country pop; 0 people's playlists)

- **now** (18%): Light On by Maggie Rogers; Nobody by Mitski; The Bones by Maren Morris; So Hot You’re Hurting My Feelings by Caroline Polachek; Juice by Lizzo; MALAMENTE (Cap.1: Augurio) by ROSALÍA; Say It by Maggie Rogers; Andromeda by Weyes Blood; July by Noah Cyrus; 7 rings by Ariana Grande
- **playlist** (0%): 
- **swapped** (16%): The Middle by Zedd, Maren Morris & Grey; This Feeling by The Chainsmokers feat. Kelsea Ballerini; 7 rings by Ariana Grande; Alaska by Maggie Rogers; Tennessee Whiskey by Chris Stapleton; Rush by Troye Sivan; Texas Sun by Khruangbin, Leon Bridges & Austin Jenkins; Motion Sickness by Phoebe Bridgers; Juice by Lizzo; Stay by Zedd & Alessia Cara
- **both** (18%): Light On by Maggie Rogers; Nobody by Mitski; The Bones by Maren Morris; So Hot You’re Hurting My Feelings by Caroline Polachek; Juice by Lizzo; MALAMENTE (Cap.1: Augurio) by ROSALÍA; Say It by Maggie Rogers; Andromeda by Weyes Blood; July by Noah Cyrus; 7 rings by Ariana Grande

### Karma Police by Radiohead (alternative rock; 939 people's playlists)

- **now** (72%): Where Is My Mind? by Pixies; Song 2 by Blur; Bitter Sweet Symphony by The Verve; Losing My Religion by R.E.M.; 1979 by The Smashing Pumpkins; Fade Into You by Mazzy Star; Black Hole Sun by Soundgarden; Wonderwall by Oasis; Everlong by Foo Fighters; Loser by Beck
- **playlist** (74%): Creep by Radiohead; Losing My Religion by R.E.M.; Come as You Are by Nirvana; Bitter Sweet Symphony by The Verve; Where Is My Mind? by Pixies; 1979 by The Smashing Pumpkins; Black Hole Sun by Soundgarden; Tonight, Tonight by The Smashing Pumpkins; Lithium by Nirvana; Drive by Incubus
- **swapped** (76%): Losing My Religion by R.E.M.; Creep by Radiohead; Where Is My Mind? by Pixies; 1979 by The Smashing Pumpkins; Come as You Are by Nirvana; Bitter Sweet Symphony by The Verve; Black Hole Sun by Soundgarden; Song 2 by Blur; Tonight, Tonight by The Smashing Pumpkins; Lithium by Nirvana
- **both** (73%): Where Is My Mind? by Pixies; Losing My Religion by R.E.M.; 1979 by The Smashing Pumpkins; Bitter Sweet Symphony by The Verve; Black Hole Sun by Soundgarden; Come as You Are by Nirvana; Song 2 by Blur; Fade Into You by Mazzy Star; Everlong by Foo Fighters; Don’t Look Back in Anger by Oasis

### Smells Like Teen Spirit by Nirvana (grunge; 1508 people's playlists)

- **now** (62%): Black Hole Sun by Soundgarden; Killing in the Name by Rage Against the Machine; Song 2 by Blur; Everlong by Foo Fighters; Seven Nation Army by The White Stripes; Wonderwall by Oasis; Zombie by The Cranberries; No Rain by Blind Melon; Enter Sandman by Metallica; Basket Case by Green Day
- **playlist** (70%): Come as You Are by Nirvana; Killing in the Name by Rage Against the Machine; Black Hole Sun by Soundgarden; Song 2 by Blur; Sweet Child o’ Mine by Guns N’ Roses; Alive by Pearl Jam; Enter Sandman by Metallica; Creep by Radiohead; Under the Bridge by Red Hot Chili Peppers; Even Flow by Pearl Jam
- **swapped** (70%): Killing in the Name by Rage Against the Machine; Black Hole Sun by Soundgarden; Come as You Are by Nirvana; Song 2 by Blur; Sweet Child o’ Mine by Guns N’ Roses; Alive by Pearl Jam; Enter Sandman by Metallica; Creep by Radiohead; Under the Bridge by Red Hot Chili Peppers; Even Flow by Pearl Jam
- **both** (66%): Black Hole Sun by Soundgarden; Killing in the Name by Rage Against the Machine; Song 2 by Blur; Enter Sandman by Metallica; Alive by Pearl Jam; Basket Case by Green Day; Wonderwall by Oasis; Even Flow by Pearl Jam; Sweet Child o’ Mine by Guns N’ Roses; Creep by Radiohead

### Dreams by Fleetwood Mac (soft rock; 619 people's playlists)

- **now** (73%): Stuck in the Middle With You by Stealers Wheel; A Horse With No Name by America; Hotel California by Eagles; Edge of Seventeen by Stevie Nicks; Baby Come Back by Player; Everybody Wants to Rule the World by Tears for Fears; Sultans of Swing by Dire Straits; You’re So Vain by Carly Simon; My Sweet Lord by George Harrison; Don’t Stop Believin’ by Journey
- **playlist** (75%): The Chain by Fleetwood Mac; Listen to the Music by The Doobie Brothers; Stand Back by Stevie Nicks; Talk to Me by Stevie Nicks; Take It Easy by Eagles; It’s Too Late by Carole King; Tiny Dancer by Elton John; Gimme Shelter by The Rolling Stones; You’re So Vain by Carly Simon; Lyin’ Eyes by Eagles
- **swapped** (75%): The Chain by Fleetwood Mac; Listen to the Music by The Doobie Brothers; Stand Back by Stevie Nicks; Talk to Me by Stevie Nicks; Take It Easy by Eagles; It’s Too Late by Carole King; Tiny Dancer by Elton John; Gimme Shelter by The Rolling Stones; You’re So Vain by Carly Simon; Lyin’ Eyes by Eagles
- **both** (75%): You’re So Vain by Carly Simon; Take It Easy by Eagles; Baby Come Back by Player; Stuck in the Middle With You by Stealers Wheel; The Chain by Fleetwood Mac; A Horse With No Name by America; Talk to Me by Stevie Nicks; Hotel California by Eagles; Edge of Seventeen by Stevie Nicks; Listen to the Music by The Doobie Brothers

### Wonderwall by Oasis (britpop; 1217 people's playlists)

- **now** (79%): Bitter Sweet Symphony by The Verve; Song 2 by Blur; What’s My Age Again? by blink‐182; What’s Up by 4 Non Blondes; Losing My Religion by R.E.M.; No Rain by Blind Melon; Two Princes by Spin Doctors; Save Tonight by Eagle‐Eye Cherry; Smells Like Teen Spirit by Nirvana; Zombie by The Cranberries
- **playlist** (85%): Don’t Look Back in Anger by Oasis; Bitter Sweet Symphony by The Verve; Song 2 by Blur; Creep by Radiohead; Closing Time by Semisonic; Losing My Religion by R.E.M.; Under the Bridge by Red Hot Chili Peppers; Mr. Jones by Counting Crows; Don’t Speak by No Doubt; Zombie by The Cranberries
- **swapped** (83%): Bitter Sweet Symphony by The Verve; Song 2 by Blur; Don’t Look Back in Anger by Oasis; Losing My Religion by R.E.M.; Creep by Radiohead; Closing Time by Semisonic; Smells Like Teen Spirit by Nirvana; Under the Bridge by Red Hot Chili Peppers; Mr. Jones by Counting Crows; Don’t Speak by No Doubt
- **both** (83%): Bitter Sweet Symphony by The Verve; Song 2 by Blur; Losing My Religion by R.E.M.; Closing Time by Semisonic; Zombie by The Cranberries; Semi‐Charmed Life by Third Eye Blind; Mr. Jones by Counting Crows; Creep by Radiohead; Save Tonight by Eagle‐Eye Cherry; Under the Bridge by Red Hot Chili Peppers

### Master of Puppets by Metallica (thrash metal; 467 people's playlists)

- **now** (86%): Symphony of Destruction by Megadeth; Cowboys From Hell by Pantera; Raining Blood by Slayer; Ace of Spades by Motörhead; Walk by Pantera; Breaking the Law by Judas Priest; Paranoid by Black Sabbath; The Trooper by Iron Maiden; Holy Diver by Dio; The Number of the Beast by Iron Maiden
- **playlist** (87%): Enter Sandman by Metallica; Raining Blood by Slayer; Walk by Pantera; Cowboys From Hell by Pantera; Angel of Death by Slayer; Paranoid by Black Sabbath; Crazy Train by Ozzy Osbourne; Ace of Spades by Motörhead; Breaking the Law by Judas Priest; Caught in a Mosh by Anthrax
- **swapped** (87%): Raining Blood by Slayer; Cowboys From Hell by Pantera; Enter Sandman by Metallica; Paranoid by Black Sabbath; Walk by Pantera; Crazy Train by Ozzy Osbourne; Breaking the Law by Judas Priest; Angel of Death by Slayer; Ace of Spades by Motörhead; Caught in a Mosh by Anthrax
- **both** (86%): Raining Blood by Slayer; Walk by Pantera; Breaking the Law by Judas Priest; Ace of Spades by Motörhead; Angel of Death by Slayer; Paranoid by Black Sabbath; Crazy Train by Ozzy Osbourne; Cemetery Gates by Pantera; Painkiller by Judas Priest; Holy Diver by Dio

### Blitzkrieg Bop by Ramones (punk; 524 people's playlists)

- **now** (79%): Anarchy in the U.K. by Sex Pistols; Blank Generation by Richard Hell & the Voidoids; Sonic Reducer by Dead Boys; Amoeba by Adolescents; London Calling by The Clash; Cherry Bomb by The Runaways; What’s My Age Again? by blink‐182; Alternative Ulster by Stiff Little Fingers; God Save the Queen by Sex Pistols; Teenage Kicks by The Undertones
- **playlist** (70%): Anarchy in the U.K. by Sex Pistols; God Save the Queen by Sex Pistols; London Calling by The Clash; Should I Stay or Should I Go by The Clash; Lust for Life by Iggy Pop; Personality Crisis by New York Dolls; Holiday in Cambodia by Dead Kennedys; California über alles by Dead Kennedys; Teenage Kicks by The Undertones; Search And Destroy by Iggy Pop
- **swapped** (70%): Anarchy in the U.K. by Sex Pistols; London Calling by The Clash; God Save the Queen by Sex Pistols; Holiday in Cambodia by Dead Kennedys; Should I Stay or Should I Go by The Clash; Lust for Life by Iggy Pop; Personality Crisis by New York Dolls; California über alles by Dead Kennedys; Teenage Kicks by The Undertones; Search And Destroy by Iggy Pop
- **both** (74%): Anarchy in the U.K. by Sex Pistols; God Save the Queen by Sex Pistols; London Calling by The Clash; Sonic Reducer by Dead Boys; Neat Neat Neat by The Damned; Personality Crisis by New York Dolls; Cherry Bomb by The Runaways; Teenage Kicks by The Undertones; California über alles by Dead Kennedys; New Rose by The Damned

### Johnny B. Goode by Chuck Berry (rock and roll; 455 people's playlists)

- **now** (47%): Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; Tutti Frutti by Little Richard; La bamba by Ritchie Valens; Runaway by Del Shannon; Green Onions by Booker T. & the MG’s; Louie Louie by The Kingsmen; C’mon Everybody by Eddie Cochran; Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps; Good Golly Miss Molly by Little Richard
- **playlist** (60%): Roll Over Beethoven by Chuck Berry; Tutti Frutti by Little Richard; Long Tall Sally by Little Richard; Rock Around the Clock by Bill Haley; Jailhouse Rock by Elvis Presley; That’ll Be the Day by Buddy Holly; Hound Dog by Elvis Presley; Great Balls of Fire by Jerry Lee Lewis; Whole Lotta Shakin’ Goin’ On by Jerry Lee Lewis; Summertime Blues by Eddie Cochran
- **swapped** (60%): Tutti Frutti by Little Richard; Roll Over Beethoven by Chuck Berry; Jailhouse Rock by Elvis Presley; Long Tall Sally by Little Richard; Great Balls of Fire by Jerry Lee Lewis; Rock Around the Clock by Bill Haley; Summertime Blues by Eddie Cochran; That’ll Be the Day by Buddy Holly; Hound Dog by Elvis Presley; Whole Lotta Shakin’ Goin’ On by Jerry Lee Lewis
- **both** (55%): Tutti Frutti by Little Richard; Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; Long Tall Sally by Little Richard; Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps; La bamba by Ritchie Valens; Let’s Twist Again by Chubby Checker; Jailhouse Rock by Elvis Presley; That’ll Be the Day by Buddy Holly; Blue Suede Shoes by Carl Perkins

### Billie Jean by Michael Jackson (pop; 1205 people's playlists)

- **now** (56%): Take On Me by a‐ha; No One by Alicia Keys; Maniac by Michael Sembello; Scream by Usher; Never Gonna Give You Up by Rick Astley; Forever by Chris Brown; Africa by Toto; Milkshake by Kelis; Self Control by Laura Branigan; I Will Always Love You by Whitney Houston
- **playlist** (62%): Beat It (single version) by Michael Jackson; Blame It on the Boogie by The Jacksons; ABC by Jackson 5; Sweet Dreams (Are Made of This) by Eurythmics; Girls Just Want to Have Fun by Cyndi Lauper; Take On Me by a‐ha; Enjoy Yourself by The Jacksons; Wake Me Up Before You Go‐Go by Wham!; I Wanna Dance With Somebody (Who Loves Me) by Whitney Houston; Tainted Love by Soft Cell
- **swapped** (56%): Beat It (single version) by Michael Jackson; No One by Alicia Keys; Blame It on the Boogie by The Jacksons; Scream by Usher; Take On Me by a‐ha; ABC by Jackson 5; Forever by Chris Brown; Sweet Dreams (Are Made of This) by Eurythmics; Milkshake by Kelis; Girls Just Want to Have Fun by Cyndi Lauper
- **both** (52%): Take On Me by a‐ha; Wake Me Up Before You Go‐Go by Wham!; Girls Just Want to Have Fun by Cyndi Lauper; Your Love by The Outfield; Self Control by Laura Branigan; Sweet Dreams (Are Made of This) by Eurythmics; Tainted Love by Soft Cell; I Wanna Dance With Somebody (Who Loves Me) by Whitney Houston; Footloose by Kenny Loggins; No One by Alicia Keys

### Blinding Lights by The Weeknd (synth-pop; 0 people's playlists)

- **now** (45%): Dance Monkey by Tones and I; Enjoy the Silence by Depeche Mode; Don’t Start Now by Dua Lipa; Sweet Dreams (Are Made of This) by Eurythmics; Roses (Imanbek remix) by SAINt JHN; It’s a Sin by Pet Shop Boys; Levitating by Dua Lipa; Falling by Trevor Daniel; Tainted Love by Soft Cell; ROXANNE by Arizona Zervas
- **playlist** (0%): 
- **swapped** (51%): Enjoy the Silence by Depeche Mode; Sweet Dreams (Are Made of This) by Eurythmics; It’s a Sin by Pet Shop Boys; Tainted Love by Soft Cell; Forever Young by Alphaville; Don’t You Want Me by The Human League; A Little Respect (7″ version) by Erasure; Trans‐Europe Express by Ed Starink; You Spin Me Round (Like a Record) by Dead or Alive; Only You by Yazoo
- **both** (45%): Dance Monkey by Tones and I; Enjoy the Silence by Depeche Mode; Don’t Start Now by Dua Lipa; Sweet Dreams (Are Made of This) by Eurythmics; Roses (Imanbek remix) by SAINt JHN; It’s a Sin by Pet Shop Boys; Levitating by Dua Lipa; Falling by Trevor Daniel; Tainted Love by Soft Cell; ROXANNE by Arizona Zervas

### Shake It Off by Taylor Swift (pop; 519 people's playlists)

- **now** (46%): All About That Bass by Meghan Trainor; Rude by MAGIC!; Cake by the Ocean by DNCE; Cool Kids by Echosmith; Work From Home by Fifth Harmony feat. Ty Dolla $ign; Classic by MKTO; Best Day of My Life by American Authors; Am I Wrong by Nico & Vinz; Budapest by George Ezra; Riptide by Vance Joy
- **playlist** (54%): All About That Bass by Meghan Trainor; Bang Bang by Jessie J; break free by Ariana Grande; Shower by Becky G; Problem by Ariana Grande; Boom Clap by Charli XCX; Blank Space by Taylor Swift; Chandelier by Sia; Maps by Maroon 5; Anaconda by Nicki Minaj
- **swapped** (54%): All About That Bass by Meghan Trainor; Bang Bang by Jessie J; break free by Ariana Grande; Shower by Becky G; Problem by Ariana Grande; Boom Clap by Charli XCX; Blank Space by Taylor Swift; Chandelier by Sia; Maps by Maroon 5; Anaconda by Nicki Minaj
- **both** (53%): All About That Bass by Meghan Trainor; Shower by Becky G; Cool Kids by Echosmith; Problem by Ariana Grande; Rude by MAGIC!; break free by Ariana Grande; Lips Are Movin by Meghan Trainor; Shut Up and Dance by WALK THE MOON; Blank Space by Taylor Swift; Cake by the Ocean by DNCE

### Fade Into You by Mazzy Star (dream pop; 483 people's playlists)

- **now** (65%): Apocalypse by Cigarettes After Sex; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; Motion Sickness by Phoebe Bridgers; Alison by Slowdive; Duvet by bôa; The Night We Met by Lord Huron; Cherry‐Coloured Funk by Cocteau Twins; Here’s Where the Story Ends by The Sundays; Where Is My Mind? by Pixies; When the Sun Hits by Slowdive
- **playlist** (52%): It Serves You Right to Suffer by John Lee Hooker; Into Dust by Mazzy Star; Connection by Elastica; Feed the Tree by Belly; Six Underground (Nellee Hooper's edit) by Sneaker Pimps; Good by Better Than Ezra; Seether by Veruca Salt; She Don’t Use Jelly by The Flaming Lips; Here and Now by Letters to Cleo; Sweet Jane by Cowboy Junkies
- **swapped** (52%): It Serves You Right to Suffer by John Lee Hooker; Into Dust by Mazzy Star; Connection by Elastica; Feed the Tree by Belly; Six Underground (Nellee Hooper's edit) by Sneaker Pimps; Good by Better Than Ezra; Seether by Veruca Salt; She Don’t Use Jelly by The Flaming Lips; Here and Now by Letters to Cleo; Sweet Jane by Cowboy Junkies
- **both** (58%): Alison by Slowdive; Here’s Where the Story Ends by The Sundays; Seether by Veruca Salt; Sweet Jane by Cowboy Junkies; Linger by The Cranberries; Apocalypse by Cigarettes After Sex; It Serves You Right to Suffer by John Lee Hooker; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; Into Dust by Mazzy Star; Motion Sickness by Phoebe Bridgers

### Teardrop by Massive Attack (trip hop; 889 people's playlists)

- **now** (86%): In the Waiting Line by Zero 7; Glory Box by Portishead; Roads by Portishead; Breathe by Télépopmusik; The Sea by Morcheeba; 6 Underground by Sneaker Pimps; Lebanese Blonde by Thievery Corporation; Porcelain by Moby; Hell Is Round the Corner by Tricky; You Wish by Nightmares on Wax
- **playlist** (86%): Angel by Massive Attack; Baby Boy by Thea; Glory Box by Portishead; Roads by Portishead; Destiny by Zero 7; In the Waiting Line by Zero 7; Porcelain by Moby; Lebanese Blonde by Thievery Corporation; Hell Is Round the Corner by Tricky; Overcome by Tricky
- **swapped** (86%): Roads by Portishead; Angel by Massive Attack; Baby Boy by Thea; In the Waiting Line by Zero 7; Glory Box by Portishead; Lebanese Blonde by Thievery Corporation; Hell Is Round the Corner by Tricky; Destiny by Zero 7; Porcelain by Moby; Overcome by Tricky
- **both** (82%): Glory Box by Portishead; In the Waiting Line by Zero 7; Roads by Portishead; Lebanese Blonde by Thievery Corporation; Porcelain by Moby; Overcome by Tricky; You Wish by Nightmares on Wax; La Femme d’argent by Air; All I Need by Air; My Friend by Groove Armada

### One More Time by Daft Punk (house; 958 people's playlists)

- **now** (44%): D.A.N.C.E. by Justice; Lady (Hear Me Tonight) by Modjo; Safe and Sound by Capital Cities; Move Your Feet by Junior Senior; Nightcall by Kavinsky & Lovefoxxx; Crazy by Gnarls Barkley; Blinding Lights by The Weeknd; Walking on a Dream by Empire of the Sun; Genesis by Justice; Hey Ya! by OutKast
- **playlist** (63%): Harder, Better, Faster, Stronger by Daft Punk; D.A.N.C.E. by Justice; Hey Ya! (radio mix) [club mix] by OutKast; The Rockafeller Skank (full version) by Fatboy Slim; Hey Boy Hey Girl by The Chemical Brothers; Feel So Close (radio edit) by Calvin Harris; Levels (radio edit) by Avicii; Lady (acoustic version) by Modjo; Music Sounds Better With You (12” club mix) by Stardust; Save the World (radio mix) by Swedish House Mafia
- **swapped** (63%): D.A.N.C.E. by Justice; Harder, Better, Faster, Stronger by Daft Punk; Hey Boy Hey Girl by The Chemical Brothers; Hey Ya! (radio mix) [club mix] by OutKast; The Rockafeller Skank (full version) by Fatboy Slim; Feel So Close (radio edit) by Calvin Harris; Levels (radio edit) by Avicii; Lady (acoustic version) by Modjo; Music Sounds Better With You (12” club mix) by Stardust; Save the World (radio mix) by Swedish House Mafia
- **both** (63%): D.A.N.C.E. by Justice; Lady (Hear Me Tonight) by Modjo; Genesis by Justice; Hey Ya! by OutKast; Hey Boy Hey Girl by The Chemical Brothers; Levels by Avicii; Musique by Daft Punk; Safe and Sound by Capital Cities; Music Sounds Better With You (12” club mix) by Stardust; Turn Around (radio edit) by Phats & Small

### Windowlicker by Aphex Twin (idm; 134 people's playlists)

- **now** (68%): I Wanna Be Your STD by Jimmy Edgar; LFO (Leeds Warehouse mix) by LFO; Roygbiv by Boards of Canada; I Love Acid by Luke Vibert; My Red Hot Car by Squarepusher; Eyen by Plaid feat. Benet Walsh; Polygon Window by Polygon Window; Atlas by Battles; Dayvan Cowboy by Boards of Canada; Herzog by Clark
- **playlist** (25%): Blow Your Whistle (radio edit) by DJ Duke; Playing With Knives by Bizarre Inc; Give It Up by The Good Men; Let the Music Use You by The Night Writers; Higher State Of Consciousness (DJ Wink's Hardhouse Mix) by Wink; Follow Me (club mix) by Aly-Us; It’s Alright by Sterling Void; Passion (Naked mix) by Gat Décor; Is There Anybody Out There? by Bassheads; Something Goin’ On (In Your Soul) by Todd Terry
- **swapped** (25%): Blow Your Whistle (radio edit) by DJ Duke; Playing With Knives by Bizarre Inc; Give It Up by The Good Men; Let the Music Use You by The Night Writers; Higher State Of Consciousness (DJ Wink's Hardhouse Mix) by Wink; Follow Me (club mix) by Aly-Us; It’s Alright by Sterling Void; Passion (Naked mix) by Gat Décor; Is There Anybody Out There? by Bassheads; Something Goin’ On (In Your Soul) by Todd Terry
- **both** (58%): My Red Hot Car by Squarepusher; Roygbiv by Boards of Canada; Amo Bishop Roden by Boards of Canada; I Wanna Be Your STD by Jimmy Edgar; Blow Your Whistle (radio edit) by DJ Duke; LFO (Leeds Warehouse mix) by LFO; Playing With Knives by Bizarre Inc; Give It Up by The Good Men; I Love Acid by Luke Vibert; Let the Music Use You by The Night Writers

### Lose Yourself by Eminem (hip hop; 890 people's playlists)

- **now** (53%): Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Heathens by twenty one pilots; Gangsta’s Paradise by Coolio featuring L.V.; In da Club by 50 Cent; bad guy by Billie Eilish; Nothing Compares 2 U by Sinéad O’Connor; Hey Ya! by OutKast; My Band by D12; Remember the Name by Fort Minor feat. Styles of Beyond; All the Small Things by blink‐182
- **playlist** (87%): 'Till I Collapse by Eminem; Shit on You by D12; In da Club by 50 Cent; Renegade by Jay-Z; Down by Yelawolf; Vegas by Bad Meets Evil; Bane by D12; Stronger by Kanye West; Y’all Ready Know by Slaughterhouse; Still D.R.E. by Dr. Dre
- **swapped** (87%): In da Club by 50 Cent; 'Till I Collapse by Eminem; Shit on You by D12; Renegade by Jay-Z; Down by Yelawolf; Still D.R.E. by Dr. Dre; Vegas by Bad Meets Evil; Bane by D12; Stronger by Kanye West; Y’all Ready Know by Slaughterhouse
- **both** (73%): In da Club by 50 Cent; Fast Lane by Bad Meets Evil; Stronger by Kanye West; Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Down by Yelawolf; Heathens by twenty one pilots; Fine Line by Eminem; Gangsta’s Paradise by Coolio featuring L.V.; Bane by D12; bad guy by Billie Eilish

### Juicy by The Notorious B.I.G. (hip hop; 603 people's playlists)

- **now** (86%): C.R.E.A.M. by Wu‐Tang Clan; It Was a Good Day by Ice Cube; Get Money by Junior M.A.F.I.A.; Regulate by Warren G; Shook Ones Pt. II by Mobb Deep; Ms. Fat Booty by Mos Def; I Got 5 on It by Luniz; Protect Ya Neck by Wu‐Tang Clan; No Diggity by Blackstreet; Survival of the Fittest by Mobb Deep
- **playlist** (84%): Hypnotize by The Notorious B.I.G.; California Love (original version) by 2Pac; It Was a Good Day by Ice Cube; Regulate by Warren G; Gin and Juice by Snoop Dogg; The Next Episode by Dr. Dre; The Humpty Dance by Digital Underground; Hip Hop Hooray by Naughty by Nature; Still D.R.E. by Dr. Dre; If I Ruled the World (Imagine That) by Nas
- **swapped** (84%): It Was a Good Day by Ice Cube; Hypnotize by The Notorious B.I.G.; California Love (original version) by 2Pac; Regulate by Warren G; Gin and Juice by Snoop Dogg; The Next Episode by Dr. Dre; The Humpty Dance by Digital Underground; Hip Hop Hooray by Naughty by Nature; C.R.E.A.M. by Wu‐Tang Clan; Still D.R.E. by Dr. Dre
- **both** (88%): It Was a Good Day by Ice Cube; Regulate by Warren G; C.R.E.A.M. by Wu‐Tang Clan; Ambitionz az a Ridah by 2Pac; Hip Hop Hooray by Naughty by Nature; The Next Episode by Dr. Dre; Mind Playing Tricks on Me by Geto Boys; Boyz-N-The-Hood by Eazy‐E; Hypnotize by The Notorious B.I.G.; Get Money by Junior M.A.F.I.A.

### HUMBLE. by Kendrick Lamar (hip hop; 0 people's playlists)

- **now** (79%): XO TOUR Llif3 by Lil Uzi Vert; iSpy by KYLE feat. Lil Yachty; Mask Off by Future; Like by Future 3; Congratulations by Post Malone feat. Quavo; King’s Dead by Jay Rock feat. Future; Panda by Desiigner; Gucci Gang by Lil Pump; rockstar by Post Malone; Strip That Down by Liam Payne feat. Quavo
- **playlist** (0%): 
- **swapped** (64%): Complexion (A Zulu Love) by Kendrick Lamar ft. Rapsody; SICKO MODE by Travis Scott; Still Life by RM with Anderson .Paak; Norf Norf by Vince Staples; Them Changes by Thundercat; The OtherSide by The Roots feat. Bilal Oliver & Greg Porn
- **both** (79%): XO TOUR Llif3 by Lil Uzi Vert; iSpy by KYLE feat. Lil Yachty; Mask Off by Future; Like by Future 3; Congratulations by Post Malone feat. Quavo; King’s Dead by Jay Rock feat. Future; Panda by Desiigner; Gucci Gang by Lil Pump; rockstar by Post Malone; Strip That Down by Liam Payne feat. Quavo

### Superstition by Stevie Wonder (funk; 890 people's playlists)

- **now** (58%): September by Earth, Wind & Fire; Spirit in the Sky by Norman Greenbaum; Play That Funky Music by Wild Cherry; Stuck in the Middle With You by Stealers Wheel; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; I Want You Back by The Jackson 5; Respect by Aretha Franklin; Green Onions by Booker T. & the MG’s; Love Train by The O’Jays; My Girl by The Temptations
- **playlist** (76%): Signed, Sealed, Delivered I’m Yours by Stevie Wonder; Brick House by Commodores; I Heard It Through the Grapevine by Marvin Gaye; Wichita Lineman by Smokey Robinson & The Miracles; Everybody's Talking by Four Tops; Papa Was A Rollin' Stone - Single Version by The Temptations; September by Earth, Wind & Fire; The First Time Ever (I Saw Your Face) by The Temptations; I Want You Back by Jackson 5; What’s Going On by Marvin Gaye
- **swapped** (76%): Signed, Sealed, Delivered I’m Yours by Stevie Wonder; Brick House by Commodores; I Heard It Through the Grapevine by Marvin Gaye; September by Earth, Wind & Fire; Wichita Lineman by Smokey Robinson & The Miracles; Everybody's Talking by Four Tops; What’s Going On by Marvin Gaye; Papa Was A Rollin' Stone - Single Version by The Temptations; The First Time Ever (I Saw Your Face) by The Temptations; I Want You Back by Jackson 5
- **both** (65%): September by Earth, Wind & Fire; Play That Funky Music by Wild Cherry; Brick House by Commodores; Respect by Aretha Franklin; I Heard It Through the Grapevine by Marvin Gaye; Easy by Commodores; Spirit in the Sky by Norman Greenbaum; Wichita Lineman by Smokey Robinson & The Miracles; Everybody's Talking by Four Tops; The First Time Ever (I Saw Your Face) by The Temptations

### Respect by Aretha Franklin (soul; 579 people's playlists)

- **now** (53%): Soul Man by Sam & Dave; Sweet Soul Music by Arthur Conley; Walk Right In by The Rooftop Singers; Land of 1000 Dances by Wilson Pickett; (I Don't Know Why) But I Do by Clarence “Frogman” Henry; Green Onions by Booker T. & the MG’s; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; My Girl by The Temptations; Sugar, Sugar by The Archies; Stand by Me by Ben E. King
- **playlist** (39%): I Say a Little Prayer by Aretha Franklin; Ring, Ring, Ring by Aaron Soul; It’s Only a Diary by Patrick Doyle; Killin' Kind by Shelby Lynne; Kiss That Girl by Sheryl Crow; Pretender Got My Heart by Alisha’s Attic; My Girl by The Temptations; Love by Rosey; Someone Like You by Dina Carroll; (Sittin’ on) The Dock of the Bay by Otis Redding
- **swapped** (38%): I Say a Little Prayer by Aretha Franklin; Ring, Ring, Ring by Aaron Soul; It’s Only a Diary by Patrick Doyle; My Girl by The Temptations; Killin' Kind by Shelby Lynne; Kiss That Girl by Sheryl Crow; (Sittin’ on) The Dock of the Bay by Otis Redding; Pretender Got My Heart by Alisha’s Attic; Love by Rosey; Someone Like You by Dina Carroll
- **both** (46%): Walk Right In by The Rooftop Singers; Sweet Soul Music by Arthur Conley; Knock on Wood by Eddie Floyd; (I Don't Know Why) But I Do by Clarence “Frogman” Henry; My Girl by The Temptations; You Can’t Hurry Love by The Supremes; Soul Man by Sam & Dave; Ring, Ring, Ring by Aaron Soul; It’s Only a Diary by Patrick Doyle; Killin' Kind by Shelby Lynne

### What's Going On by Marvin Gaye (soul; 435 people's playlists)

- **now** (77%): Smiling Faces Sometimes by The Undisputed Truth; What Becomes of the Broken Hearted by Jimmy Ruffin; Let’s Stay Together by Al Green; Respect by Aretha Franklin; War by Edwin Starr; Ain’t No Sunshine by Bill Withers; My Girl by The Temptations; A Change Is Gonna Come by Sam Cooke; Midnight Train to Georgia by Gladys Knight & the Pips; People Get Ready by The Impressions
- **playlist** (77%): You Are Everything by Diana Ross; I Heard It Through the Grapevine by Marvin Gaye; The First Time Ever (I Saw Your Face) by The Temptations; Reach Out I’ll Be There by Four Tops; Wichita Lineman by Smokey Robinson & The Miracles; Everybody's Talking by Four Tops; Papa Was A Rollin' Stone - Single Version by The Temptations; Stop! In the Name of Love by The Supremes; Jumpin’ Jack Flash by Thelma Houston; What Becomes of the Brokenhearted by Jimmy Ruffin
- **swapped** (77%): You Are Everything by Diana Ross; I Heard It Through the Grapevine by Marvin Gaye; The First Time Ever (I Saw Your Face) by The Temptations; Reach Out I’ll Be There by Four Tops; Wichita Lineman by Smokey Robinson & The Miracles; Everybody's Talking by Four Tops; Papa Was A Rollin' Stone - Single Version by The Temptations; Stop! In the Name of Love by The Supremes; Jumpin’ Jack Flash by Thelma Houston; What Becomes of the Brokenhearted by Jimmy Ruffin
- **both** (77%): War by Edwin Starr; Easy by Commodores; Smiling Faces Sometimes by The Undisputed Truth; The First Time Ever (I Saw Your Face) by The Temptations; What Becomes of the Broken Hearted by Jimmy Ruffin; Wichita Lineman by Smokey Robinson & The Miracles; Let’s Stay Together by Al Green; Everybody's Talking by Four Tops; Respect by Aretha Franklin; Jumpin’ Jack Flash by Thelma Houston

### So What by Miles Davis (jazz; 340 people's playlists)

- **now** (92%): ’Round Midnight by Miles Davis Quintet; Take Five by Dave Brubeck Quartet; Goodbye Pork Pie Hat by Charles Mingus; Moanin' by Art Blakey & The Jazz Messengers; Take Five by Dave Brubeck; Dedicated to You by Freddie Hubbard; Watermelon Man by Herbie Hancock; Django by Grant Green; Monk’s Dream by Thelonious Monk Trio; Stolen Moments by Oliver Nelson
- **playlist** (83%): Freddie Freeloader by Miles Davis; My Favorite Things by John Coltrane; In a Sentimental Mood by Duke Ellington; Take Five by Dave Brubeck; St. Thomas by Sonny Rollins; Blue Monk by Art Blakey & The Jazz Messengers; Take the "A" Train by Duke Ellington & His Orchestra; Moanin by Art Blakey; Straight, No Chaser by Thelonious Monk; Django by The Modern Jazz Quartet
- **swapped** (83%): My Favorite Things by John Coltrane; Freddie Freeloader by Miles Davis; In a Sentimental Mood by Duke Ellington; Take Five by Dave Brubeck; St. Thomas by Sonny Rollins; Blue Monk by Art Blakey & The Jazz Messengers; Ornithology by Charlie Parker; Take the "A" Train by Duke Ellington & His Orchestra; Moanin by Art Blakey; Straight, No Chaser by Thelonious Monk
- **both** (91%): My Favorite Things by John Coltrane; Take Five by Dave Brubeck; Lonely Woman by Ornette Coleman; Cantaloupe Island by Herbie Hancock; ’Round Midnight by Miles Davis Quintet; Take Five by Dave Brubeck Quartet; Goodbye Pork Pie Hat by Charles Mingus; Blue Monk by Art Blakey & The Jazz Messengers; In a Sentimental Mood by Duke Ellington; Django by The Modern Jazz Quartet

### Take Five by Dave Brubeck Quartet (jazz; 187 people's playlists)

- **now** (95%): Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard; Our Love Is Here to Stay by Marcus Roberts; It Never Entered My Mind by Mulgrew Miller & Wingspan; They Didn’t Believe Me by Beegie Adair; My Romance by Gene Ammons; Goodbye Pork Pie Hat by Charles Mingus; I Got It Bad and That Ain’t Good by The Oscar Peterson Trio; Moanin' by Art Blakey & The Jazz Messengers; Tranquillity by Bobby Hutcherson; When It’s Sleepytime Down South by Wynton Marsalis
- **playlist** (81%): Three to Get Ready by The Dave Brubeck Quartet; St. Thomas by Sonny Rollins; So What by Miles Davis; Birdland by Weather Report; Flamenco Sketches by Miles Davis; Cantaloupe Island by Herbie Hancock; Desafinado by Stan Getz; In a Sentimental Mood by Duke Ellington; Sing, Sing, Sing by Benny Goodman; Moanin by Art Blakey
- **swapped** (81%): So What by Miles Davis; Three to Get Ready by The Dave Brubeck Quartet; St. Thomas by Sonny Rollins; Birdland by Weather Report; Flamenco Sketches by Miles Davis; Cantaloupe Island by Herbie Hancock; Desafinado by Stan Getz; In a Sentimental Mood by Duke Ellington; Sing, Sing, Sing by Benny Goodman; Moanin by Art Blakey
- **both** (96%): So What by Miles Davis; Cantaloupe Island by Herbie Hancock; Naima by John Coltrane; Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard; Three to Get Ready by The Dave Brubeck Quartet; Our Love Is Here to Stay by Marcus Roberts; St. Thomas by Sonny Rollins; It Never Entered My Mind by Mulgrew Miller & Wingspan; Birdland by Weather Report; They Didn’t Believe Me by Beegie Adair

### The Thrill Is Gone by B.B. King (blues; 212 people's playlists)

- **now** (88%): Going Down by Freddie King; Damn Right, I’ve Got the Blues by Buddy Guy; Dust My Broom by Elmore James; Spoonful by Howlin’ Wolf; Born Under a Bad Sign by Albert King; Boom Boom by John Lee Hooker; My Babe by Little Walter; Mannish Boy by Muddy Waters; Sweet Home Chicago by Robert Johnson; Tears in Heaven by Eric Clapton
- **playlist** (81%): Rock Me Baby by B.B. King; One Bourbon, One Scotch, One Beer by John Lee Hooker; I’m in the Mood by John Lee Hooker; Sinner’s Prayer by Ray Charles; Mannish Boy by Muddy Waters; I’m Your Hoochie Coochie Man by Muddy Waters; Smokestack Lightnin’ by Howlin’ Wolf; Before You Accuse Me by Eric Clapton; Leaving Trunk by Taj Mahal; Sweet Home Chicago by Robert Johnson
- **swapped** (82%): Rock Me Baby by B.B. King; Mannish Boy by Muddy Waters; One Bourbon, One Scotch, One Beer by John Lee Hooker; I’m in the Mood by John Lee Hooker; Sinner’s Prayer by Ray Charles; Sweet Home Chicago by Robert Johnson; I’m Your Hoochie Coochie Man by Muddy Waters; Smokestack Lightnin’ by Howlin’ Wolf; My Babe by Little Walter; Before You Accuse Me by Eric Clapton
- **both** (85%): Rock Me Baby by B.B. King; One Bourbon, One Scotch, One Beer by John Lee Hooker; Mannish Boy by Muddy Waters; I’m in the Mood by John Lee Hooker; My Babe by Little Walter; Sinner’s Prayer by Ray Charles; Sweet Home Chicago by Robert Johnson; I’m Your Hoochie Coochie Man by Muddy Waters; Leaving Trunk by Taj Mahal; Spoonful by Howlin’ Wolf

### Three Little Birds by Bob Marley & The Wailers (reggae; 626 people's playlists)

- **now** (67%): Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Riptide by Vance Joy; Legalize It by Peter Tosh; Don’t Worry, Be Happy by Bobby McFerrin; Pass the Dutchie by Musical Youth; You Can Get It If You Really Want by Jimmy Cliff; Night Nurse by Gregory Isaacs; The Harder They Come by Jimmy Cliff; The International Herb by Culture
- **playlist** (85%): Buffalo Soldier by Bob Marley & The Wailers; Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Judge Not by Robert Marley; True to Myself by Ziggy Marley; Beach in Hawaii by Ziggy Marley; Kingston Town by UB40; King Without a Crown by Matisyahu; Time of Your Song by Matisyahu; Welcome to Jamrock by Damian Marley
- **swapped** (85%): Get Up, Stand Up by The Wailers; Buffalo Soldier by Bob Marley & The Wailers; I Shot the Sheriff by The Wailers; Judge Not by Robert Marley; True to Myself by Ziggy Marley; Beach in Hawaii by Ziggy Marley; Kingston Town by UB40; King Without a Crown by Matisyahu; Time of Your Song by Matisyahu; Welcome to Jamrock by Damian Marley
- **both** (75%): True to Myself by Ziggy Marley; You Can Get It If You Really Want by Jimmy Cliff; Don’t Worry, Be Happy by Bobby McFerrin; Sweat (A La La La La Long) by Inner Circle; Funky Kingston by Toots & The Maytals; Israelites by Desmond Dekker; Murder She Wrote by Chaka Demus & Pliers; Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Buffalo Soldier by Bob Marley & The Wailers

### Blowin' in the Wind by Bob Dylan (folk; 287 people's playlists)

- **now** (33%): For What It’s Worth by Buffalo Springfield; Be My Baby by The Ronettes; People Get Ready by The Impressions; The Sound of Silence by Simon & Garfunkel; A Change Is Gonna Come by Sam Cooke; Imagine by John Lennon; Johnny B. Goode by Chuck Berry; London Calling by The Clash; Sittin' On The Dock Of The Bay by Otis Redding; Fortunate Son by Creedence Clearwater Revival
- **playlist** (54%): California by Bob Dylan; Mrs. Robinson by Simon & Garfunkel; (Sittin’ on) The Dock of the Bay by Otis Redding; Johnny B. Goode by Chuck Berry; You’ve Lost That Lovin’ Feelin’ by The Righteous Brothers; Have You Ever Seen the Rain? by Creedence Clearwater Revival; American Pie by Don McLean; Bridge Over Troubled Water by Simon & Garfunkel; San Francisco (Be Sure to Wear Flowers in Your Hair) by Scott McKenzie; Mr. Tambourine Man by The Byrds
- **swapped** (54%): California by Bob Dylan; Mrs. Robinson by Simon & Garfunkel; (Sittin’ on) The Dock of the Bay by Otis Redding; Johnny B. Goode by Chuck Berry; You’ve Lost That Lovin’ Feelin’ by The Righteous Brothers; Have You Ever Seen the Rain? by Creedence Clearwater Revival; American Pie by Don McLean; Bridge Over Troubled Water by Simon & Garfunkel; San Francisco (Be Sure to Wear Flowers in Your Hair) by Scott McKenzie; Mr. Tambourine Man by The Byrds
- **both** (45%): Johnny B. Goode by Chuck Berry; Be My Baby by The Ronettes; Mr. Tambourine Man by The Byrds; Mrs. Robinson by Simon & Garfunkel; A Change Is Gonna Come by Sam Cooke; Born to Run by Bruce Springsteen; Hound Dog by Elvis Presley; For What It’s Worth by Buffalo Springfield; California by Bob Dylan; You’ve Lost That Lovin’ Feelin’ by The Righteous Brothers

### Fast Car by Tracy Chapman (folk pop; 543 people's playlists)

- **now** (39%): Nothing Compares 2 U by Sinéad O’Connor; Let Her Go by Passenger; Free Fallin’ by Tom Petty; Don’t Dream It’s Over by Crowded House; Down Under by Men at Work; I’m Gonna Be (500 Miles) by The Proclaimers; Save Tonight by Eagle‐Eye Cherry; Stand by Me by Ben E. King; Take On Me by a‐ha; Time After Time by Cyndi Lauper
- **playlist** (46%): Talkin’ Bout a Revolution by Tracy Chapman; Feels Like Home by Chantal Kreviazuk; Let Her Go by Passenger; Stay by Lisa Loeb & Nine Stories; Hands by Jewel; Walking in Memphis by Marc Cohn; I Won’t Give Up by Jason Mraz; Stay With Me by Sam Smith; Iris by The Goo Goo Dolls; A Thousand Years by Christina Perri
- **swapped** (50%): Talkin’ Bout a Revolution by Tracy Chapman; Feels Like Home by Chantal Kreviazuk; Let Her Go by Passenger; Stay by Lisa Loeb & Nine Stories; Hands by Jewel; Walking in Memphis by Marc Cohn; I Won’t Give Up by Jason Mraz; Stay With Me by Sam Smith; Iris by The Goo Goo Dolls; Ironic by Alanis Morissette
- **both** (52%): Let Her Go by Passenger; Nothing Compares 2 U by Sinéad O’Connor; Talkin’ Bout a Revolution by Tracy Chapman; Feels Like Home by Chantal Kreviazuk; Free Fallin’ by Tom Petty; Hands by Jewel; Don’t Dream It’s Over by Crowded House; Stay by Lisa Loeb & Nine Stories; Down Under by Men at Work; Walking in Memphis by Marc Cohn

### Chan Chan by Buena Vista Social Club (son cubano; 220 people's playlists)

- **now** (36%): La camisa negra by Juanes; Mandinga by Rubén González; Amor verdadero by Afro-Cuban All Stars; Tuyo by Rodrigo Amarante; Rain Over Me by Pitbull featuring Marc Anthony; La vida es un carnaval by Celia Cruz; ¿Dónde estabas tú? by Omara Portuondo; Labios compartidos by Maná; Bamboleo by Gipsy Kings; Oye como va by Tito Puente
- **playlist** (31%): Mais que nada by Sérgio Mendes & Brasil ’66; Me gustas tú by Manu Chao; The Girl from Ipanema by Stan Getz; At Last by Etta James; Ain’t No Sunshine by Bill Withers; Three Little Birds by Bob Marley & The Wailers
- **swapped** (35%): Mais que nada by Sérgio Mendes & Brasil ’66; La camisa negra by Juanes; Me gustas tú by Manu Chao; Rain Over Me by Pitbull featuring Marc Anthony; The Girl from Ipanema by Stan Getz; La vida es un carnaval by Celia Cruz; At Last by Etta James; Labios compartidos by Maná; Ain’t No Sunshine by Bill Withers; Oye como va by Tito Puente
- **both** (38%): Me gustas tú by Manu Chao; La camisa negra by Juanes; Ain’t No Sunshine by Bill Withers; Mandinga by Rubén González; Amor verdadero by Afro-Cuban All Stars; La engañadora by Buena Vista Social Club; Tuyo by Rodrigo Amarante; Rain Over Me by Pitbull featuring Marc Anthony; Mais que nada by Sérgio Mendes & Brasil ’66; La vida es un carnaval by Celia Cruz

### cardigan by Taylor Swift (indie folk (artist mostly pop); 0 people's playlists)

- **now** (24%): Heather by Conan Gray; ceilings by Lizzy McAlpine; deja vu by Olivia Rodrigo; Levitating by Dua Lipa; drivers license by Olivia Rodrigo; Until I Found You by Stephen Sanchez; Watermelon Sugar by Harry Styles; Break My Heart by Dua Lipa; we fell in love in october by girl in red; Kyoto by Phoebe Bridgers
- **playlist** (0%): 
- **swapped** (8%): 7 rings by Ariana Grande; Levitating by Dua Lipa; Lilith by Halsey; Royals by Lorde; Come & Get It by Selena Gomez; The A Team by Ed Sheeran; I Love It by Icona Pop feat. Charli XCX; Give Your Heart a Break by Demi Lovato; Wicked Games by The Weeknd; Boyfriend by Justin Bieber
- **both** (24%): Heather by Conan Gray; ceilings by Lizzy McAlpine; deja vu by Olivia Rodrigo; Levitating by Dua Lipa; drivers license by Olivia Rodrigo; Until I Found You by Stephen Sanchez; Watermelon Sugar by Harry Styles; Break My Heart by Dua Lipa; we fell in love in october by girl in red; Kyoto by Phoebe Bridgers

### TEXAS HOLD 'EM by Beyoncé (country (artist mostly R&B); 0 people's playlists)

- **now** (50%): Scared to Start by Michael Marcagi; Hurt by Johnny Cash; Beautiful Things by Benson Boone; On the Road Again by Willie Nelson; La noia by Angelina Mango; Jolene by Dolly Parton; Home by Good Neighbours; You’re Still the One by Shania Twain; Lose Control by Teddy Swims; Take Me Home, Country Roads by John Denver
- **playlist** (0%): 
- **swapped** (73%): Hurt by Johnny Cash; On the Road Again by Willie Nelson; Jolene by Dolly Parton; You’re Still the One by Shania Twain; Take Me Home, Country Roads by John Denver; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; The Gambler by Kenny Rogers; Wichita Lineman by Glen Campbell; Some Velvet Morning by Nancy Sinatra & Lee Hazlewood
- **both** (50%): Scared to Start by Michael Marcagi; Hurt by Johnny Cash; Beautiful Things by Benson Boone; On the Road Again by Willie Nelson; La noia by Angelina Mango; Jolene by Dolly Parton; Home by Good Neighbours; You’re Still the One by Shania Twain; Lose Control by Teddy Swims; Take Me Home, Country Roads by John Denver

### BREAK MY SOUL by Beyoncé (house (artist mostly R&B); 0 people's playlists)

- **now** (5%): About Damn Time by Lizzo; Sunroof by Nicky Youre & dazy; Afraid to Feel by LF SYSTEM; APESHIT by THE CARTERS; As It Was by Harry Styles; Surprise by Chlöe; 2 Be Loved (Am I Ready) by Lizzo; Hold the Girl by Rina Sawayama; DESPECHÁ by ROSALÍA; Treat Me by Chlöe
- **playlist** (0%): 
- **swapped** (0%): 7 rings by Ariana Grande; Wicked Games by The Weeknd; Backseat Freestyle by Kendrick Lamar; Best I Ever Had by Drake; Poker Face by Lady Gaga; The A Team by Ed Sheeran; Only Girl (In the World) by Rihanna; Super Bass by Nicki Minaj; 99 Problems by Jay‐Z; Love Story by Taylor Swift
- **both** (5%): About Damn Time by Lizzo; Sunroof by Nicky Youre & dazy; Afraid to Feel by LF SYSTEM; APESHIT by THE CARTERS; As It Was by Harry Styles; Surprise by Chlöe; 2 Be Loved (Am I Ready) by Lizzo; Hold the Girl by Rina Sawayama; DESPECHÁ by ROSALÍA; Treat Me by Chlöe

### Everything in Its Right Place by Radiohead (electronic (artist mostly rock); 528 people's playlists)

- **now** (30%): Where Is My Mind? by Pixies; In the Aeroplane Over the Sea by Neutral Milk Hotel; Harder, Better, Faster, Stronger by Daft Punk; Enjoy the Silence by Depeche Mode; Black Swan by Thom Yorke; Porcelain by Moby; Only Shallow by My Bloody Valentine; Invaders Must Die by The Prodigy; When You Sleep by My Bloody Valentine; Jóga by Björk
- **playlist** (27%): Idioteque by Radiohead; Svefn‐g‐englar by Sigur Rós; Harrowdown Hill by Thom Yorke; All Is Full of Love (original mix) by Björk; Do You Realize?? by The Flaming Lips; Crystalised by The xx; Teardrop by Massive Attack; Islands by The xx; In the Waiting Line by Zero 7; Maps by Yeah Yeah Yeahs
- **swapped** (38%): Idioteque by Radiohead; Harder, Better, Faster, Stronger by Daft Punk; Svefn‐g‐englar by Sigur Rós; Enjoy the Silence by Depeche Mode; Harrowdown Hill by Thom Yorke; Porcelain by Moby; All Is Full of Love (original mix) by Björk; Invaders Must Die by The Prodigy; Do You Realize?? by The Flaming Lips; Jóga by Björk
- **both** (31%): Teardrop by Massive Attack; Harrowdown Hill by Thom Yorke; Do You Realize?? by The Flaming Lips; Roads by Portishead; Svefn‐g‐englar by Sigur Rós; Glory Box by Portishead; Such Great Heights by The Postal Service; Where Is My Mind? by Pixies; In the Aeroplane Over the Sea by Neutral Milk Hotel; Harder, Better, Faster, Stronger by Daft Punk

### Heartless by Kanye West (synth-pop (artist mostly hip hop); 426 people's playlists)

- **now** (40%): Reborn by KIDS SEE GHOSTS; Harder, Better, Faster, Stronger by Daft Punk; 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima; Enjoy the Silence by Depeche Mode; Porcelain by Moby; Invaders Must Die by The Prodigy; Jóga by Björk; Hey Boy Hey Girl by The Chemical Brothers; Born Slippy by Underworld; family ties by Baby Keem & Kendrick Lamar
- **playlist** (26%): Love Lockdown by Kanye West; American Boy by Estelle; Slow Jamz by Twista; Knock You Down by Keri Hilson; Forever by Drake; Down by Jay Sean; Birthday Sex by Jeremih; Right Now (Na Na Na) by Akon; Still D.R.E. by Dr. Dre; Ego by Beyoncé
- **swapped** (44%): Love Lockdown by Kanye West; Harder, Better, Faster, Stronger by Daft Punk; American Boy by Estelle; Enjoy the Silence by Depeche Mode; Slow Jamz by Twista; Porcelain by Moby; Knock You Down by Keri Hilson; Invaders Must Die by The Prodigy; Forever by Drake; Jóga by Björk
- **both** (33%): Replay by Iyaz; Reborn by KIDS SEE GHOSTS; Harder, Better, Faster, Stronger by Daft Punk; Love Lockdown by Kanye West; 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima; Enjoy the Silence by Depeche Mode; Slow Jamz by Twista; Porcelain by Moby; American Boy by Estelle; Invaders Must Die by The Prodigy

### Old Town Road by Lil Nas X (country rap (artist mostly pop and hip hop); 0 people's playlists)

- **now** (34%): bad guy by Billie Eilish; Don't by eAeon feat. RM; Hurt by Johnny Cash; On the Road Again by Willie Nelson; Someone You Loved by Lewis Capaldi; Jolene by Dolly Parton; Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Lalala by Y2K & bbno$; You’re Still the One by Shania Twain; Don’t Call Me Up by Mabel
- **playlist** (0%): 
- **swapped** (60%): Hurt by Johnny Cash; On the Road Again by Willie Nelson; Jolene by Dolly Parton; You’re Still the One by Shania Twain; Take Me Home, Country Roads by John Denver; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; The Gambler by Kenny Rogers; Wichita Lineman by Glen Campbell; Some Velvet Morning by Nancy Sinatra & Lee Hazlewood
- **both** (34%): bad guy by Billie Eilish; Don't by eAeon feat. RM; Hurt by Johnny Cash; On the Road Again by Willie Nelson; Someone You Loved by Lewis Capaldi; Jolene by Dolly Parton; Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Lalala by Y2K & bbno$; You’re Still the One by Shania Twain; Don’t Call Me Up by Mabel

### I Had Some Help by Post Malone (country (artist mostly hip hop and pop); 0 people's playlists)

- **now** (40%): A Bar Song (Tipsy) by Shaboozey; Hurt by Johnny Cash; Austin (Boots Stop Workin’) by Dasha; On the Road Again by Willie Nelson; Stargazing by Myles Smith; Jolene by Dolly Parton; Belong Together by Mark Ambor; You’re Still the One by Shania Twain; Beautiful Things by Benson Boone; Take Me Home, Country Roads by John Denver
- **playlist** (0%): 
- **swapped** (63%): Hurt by Johnny Cash; On the Road Again by Willie Nelson; Jolene by Dolly Parton; You’re Still the One by Shania Twain; Take Me Home, Country Roads by John Denver; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; The Gambler by Kenny Rogers; Wichita Lineman by Glen Campbell; Some Velvet Morning by Nancy Sinatra & Lee Hazlewood
- **both** (40%): A Bar Song (Tipsy) by Shaboozey; Hurt by Johnny Cash; Austin (Boots Stop Workin’) by Dasha; On the Road Again by Willie Nelson; Stargazing by Myles Smith; Jolene by Dolly Parton; Belong Together by Mark Ambor; You’re Still the One by Shania Twain; Beautiful Things by Benson Boone; Take Me Home, Country Roads by John Denver

### Get Lucky by Daft Punk (disco (artist mostly house); 2832 people's playlists)

- **now** (19%): Royals by Lorde; Dancing Queen by ABBA; Riptide by Vance Joy; Stayin’ Alive by Bee Gees; Safe and Sound by Capital Cities; Daddy Cool by Boney M.; Rather Be by Clean Bandit feat. Jess Glynne; Hot Stuff by Donna Summer; Rude by MAGIC!; Upside Down by Diana Ross
- **playlist** (5%): Blurred Lines by Robin Thicke; Wake Me Up by Avicii; Happy (From Despicable Me 2) by Pharrell Williams; I Love It by Icona Pop; Safe and Sound by Capital Cities; I Need Your Love by Calvin Harris; Pompeii by Bastille; Treasure by Bruno Mars; We Can’t Stop by Miley Cyrus; Royals by Lorde
- **swapped** (20%): Blurred Lines by Robin Thicke; Dancing Queen by ABBA; Wake Me Up by Avicii; Stayin’ Alive by Bee Gees; Happy (From Despicable Me 2) by Pharrell Williams; Daddy Cool by Boney M.; I Love It by Icona Pop; Hot Stuff by Donna Summer; Safe and Sound by Capital Cities; Upside Down by Diana Ross
- **both** (13%): Safe and Sound by Capital Cities; Blurred Lines by Robin Thicke; Wake Me Up by Avicii; Royals by Lorde; Love Me Again by John Newman; Dancing Queen by ABBA; Riptide by Vance Joy; Stayin’ Alive by Bee Gees; Blow Your Whistle (radio edit) by DJ Duke; Daddy Cool by Boney M.

### Love on the Brain by Rihanna (soul (artist mostly pop and R&B); 0 people's playlists)

- **now** (26%): Starving by Hailee Steinfeld & Grey feat. Zedd; Superstition by Stevie Wonder; Work From Home by Fifth Harmony feat. Ty Dolla $ign; What’s Going On by Marvin Gaye; Issues by Julia Michaels; Feeling Good by Nina Simone; PILLOWTALK by ZAYN; Respect by Aretha Franklin; Scars to Your Beautiful by Alessia Cara; Hit the Road Jack by Ray Charles
- **playlist** (0%): 
- **swapped** (57%): Superstition by Stevie Wonder; What’s Going On by Marvin Gaye; Feeling Good by Nina Simone; Respect by Aretha Franklin; Hit the Road Jack by Ray Charles; I Feel Good by James Brown; I Want You Back by The Jackson 5; (Sittin’ on) The Dock of the Bay by Otis Redding; Let’s Stay Together by Al Green; Ain’t No Sunshine by Bill Withers
- **both** (26%): Starving by Hailee Steinfeld & Grey feat. Zedd; Superstition by Stevie Wonder; Work From Home by Fifth Harmony feat. Ty Dolla $ign; What’s Going On by Marvin Gaye; Issues by Julia Michaels; Feeling Good by Nina Simone; PILLOWTALK by ZAYN; Respect by Aretha Franklin; Scars to Your Beautiful by Alessia Cara; Hit the Road Jack by Ray Charles

### Shallow by Lady Gaga (country ballad (artist mostly dance-pop); 0 people's playlists)

- **now** (25%): Black Eyes by Bradley Cooper; Jockey Full of Bourbon by Tom Waits; Maybe It’s Time by Bradley Cooper; Suzanne by Leonard Cohen; You Can Call Me Al by Paul Simon; A Case of You by Joni Mitchell; Hurdy Gurdy Man by Donovan; Luka by Suzanne Vega; Diamonds & Rust by Joan Baez; A New England by Billy Bragg
- **playlist** (0%): 
- **swapped** (36%): Jockey Full of Bourbon by Tom Waits; Suzanne by Leonard Cohen; You Can Call Me Al by Paul Simon; A Case of You by Joni Mitchell; Hurdy Gurdy Man by Donovan; Luka by Suzanne Vega; Diamonds & Rust by Joan Baez; A New England by Billy Bragg; Take Me Home, Country Roads by John Denver; A Love That Will Never Grow Old by Emmylou Harris
- **both** (25%): Black Eyes by Bradley Cooper; Jockey Full of Bourbon by Tom Waits; Maybe It’s Time by Bradley Cooper; Suzanne by Leonard Cohen; You Can Call Me Al by Paul Simon; A Case of You by Joni Mitchell; Hurdy Gurdy Man by Donovan; Luka by Suzanne Vega; Diamonds & Rust by Joan Baez; A New England by Billy Bragg

### Another One Bites the Dust by Queen (funk (artist mostly rock); 887 people's playlists)

- **now** (0%): Eye of the Tiger by Survivor; Take On Me by a‐ha; Don’t Stop Believin’ by Journey; Down Under by Men at Work; Jump by Van Halen; Tainted Love by Soft Cell; Your Love by The Outfield; Africa by Toto; I Love Rock ’n’ Roll by Joan Jett & the Blackhearts; Livin’ on a Prayer by Bon Jovi
- **playlist** (0%): No‐One but You by Queen; Sweet Child o’ Mine by Guns N’ Roses; Sultans of Swing by Dire Straits; Livin’ on a Prayer by Bon Jovi; Smoke on the Water by Deep Purple; Sweet Home Alabama by Lynyrd Skynyrd; The Final Countdown by Europe; Eye of the Tiger by Survivor; Who Are You by The Who; La Grange by ZZ Top
- **swapped** (0%): Sweet Child o’ Mine by Guns N’ Roses; No‐One but You by Queen; Sultans of Swing by Dire Straits; Livin’ on a Prayer by Bon Jovi; Smoke on the Water by Deep Purple; Sweet Home Alabama by Lynyrd Skynyrd; The Final Countdown by Europe; Eye of the Tiger by Survivor; Who Are You by The Who; La Grange by ZZ Top
- **both** (0%): Eye of the Tiger by Survivor; Livin’ on a Prayer by Bon Jovi; Sweet Child o’ Mine by Guns N’ Roses; Sweet Home Alabama by Lynyrd Skynyrd; Sultans of Swing by Dire Straits; Should I Stay or Should I Go by The Clash; Your Love by The Outfield; The Final Countdown by Europe; Carry On Wayward Son by Kansas; Hold the Line by Toto

### Heart of Glass by Blondie (disco (artist mostly new wave); 662 people's playlists)

- **now** (0%): Echo Beach by Martha and the Muffins; Video Killed the Radio Star by The Buggles; E=mc² by Big Audio Dynamite; My Sharona by The Knack; Love Shack by The B‐52s; Cherry Bomb by The Runaways; Don’t You Want Me by The Human League; Walk Like an Egyptian by The Bangles; We Got the Beat by The Go‐Go’s; Making Plans for Nigel by XTC
- **playlist** (2%): Call Me by Blondie; Sweet Dreams (Are Made of This) by Eurythmics; Don’t You Want Me by The Human League; Everybody Wants to Rule the World by Tears for Fears; Take On Me by a‐ha; Video Killed the Radio Star by The Buggles; Don’t You (Forget About Me) by Simple Minds; Karma Chameleon by Culture Club; I Ran (So Far Away) (re-recorded/remastered) by A Flock of Seagulls; Kids in America by Kim Wilde
- **swapped** (2%): Everybody Wants to Rule the World by Tears for Fears; Call Me by Blondie; Sweet Dreams (Are Made of This) by Eurythmics; Don’t You Want Me by The Human League; Take On Me by a‐ha; Video Killed the Radio Star by The Buggles; Don’t You (Forget About Me) by Simple Minds; Karma Chameleon by Culture Club; I Ran (So Far Away) (re-recorded/remastered) by A Flock of Seagulls; Kids in America by Kim Wilde
- **both** (1%): Video Killed the Radio Star by The Buggles; Don’t You Want Me by The Human League; Sweet Dreams (Are Made of This) by Eurythmics; Walk Like an Egyptian by The Bangles; Don’t You (Forget About Me) by Simple Minds; Echo Beach by Martha and the Muffins; Call Me by Blondie; When You’re in Love With a Beautiful Woman by Dr. Hook; E=mc² by Big Audio Dynamite; Everybody Wants to Rule the World by Tears for Fears

### Miss You by The Rolling Stones (disco (artist mostly rock); 334 people's playlists)

- **now** (0%): Stuck in the Middle With You by Stealers Wheel; More Than a Feeling by Boston; Long Train Runnin’ by The Doobie Brothers; Sunshine of Your Love by Cream; The Boys Are Back in Town by Thin Lizzy; A Horse With No Name by America; My Sweet Lord by George Harrison; Dreams by Fleetwood Mac; Sultans of Swing by Dire Straits; La Grange by ZZ Top
- **playlist** (7%): Beast of Burden (remastered) by The Rolling Stones; Good Times by Chic; Love Is the Drug by Roxy Music; Brick House by Commodores; Rhiannon by Fleetwood Mac; Got to Give It Up by Marvin Gaye; Proud Mary by Creedence Clearwater Revival; Sweet Home Alabama by Lynyrd Skynyrd; Sultans of Swing by Dire Straits; Tom Sawyer by Rush
- **swapped** (7%): Beast of Burden (remastered) by The Rolling Stones; Good Times by Chic; Love Is the Drug by Roxy Music; Brick House by Commodores; Rhiannon by Fleetwood Mac; Got to Give It Up by Marvin Gaye; Proud Mary by Creedence Clearwater Revival; Sweet Home Alabama by Lynyrd Skynyrd; Sultans of Swing by Dire Straits; Tom Sawyer by Rush
- **both** (0%): Rhiannon by Fleetwood Mac; Sultans of Swing by Dire Straits; More Than a Feeling by Boston; Sweet Home Alabama by Lynyrd Skynyrd; Proud Mary by Creedence Clearwater Revival; Roxanne by The Police; Bad Moon Rising by Creedence Clearwater Revival; London Calling by The Clash; Stuck in the Middle With You by Stealers Wheel; Beast of Burden (remastered) by The Rolling Stones

### I Was Made for Lovin' You by KISS (disco (artist mostly hard rock); 483 people's playlists)

- **now** (0%): Black Betty by Ram Jam; Poison by Alice Cooper; Eye of the Tiger by Survivor; Jump by Van Halen; We’re Not Gonna Take It by Twisted Sister; The Final Countdown by Europe; Hold the Line by Toto; More Than a Feeling by Boston; Your Love by The Outfield; I Love Rock ’n’ Roll by Joan Jett & the Blackhearts
- **playlist** (0%): Don’t Cry Out Loud by Elkie Brooks; Kissing Gate by Sam Brown; Night’s in White Satin by Elkie Brooks; What Kind of Fool by All About Eve; Love Hurts by Jim Capaldi; All the Way From America by Joan Armatrading; Womankind by Little Angels; High on Emotion by Chris de Burgh; We’re All Alone by Rita Coolidge; Leaving Me Now by Level 42
- **swapped** (0%): Don’t Cry Out Loud by Elkie Brooks; Kissing Gate by Sam Brown; Night’s in White Satin by Elkie Brooks; What Kind of Fool by All About Eve; Love Hurts by Jim Capaldi; All the Way From America by Joan Armatrading; Womankind by Little Angels; High on Emotion by Chris de Burgh; We’re All Alone by Rita Coolidge; Leaving Me Now by Level 42
- **both** (0%): Black Betty by Ram Jam; Don’t Cry Out Loud by Elkie Brooks; Poison by Alice Cooper; Kissing Gate by Sam Brown; Eye of the Tiger by Survivor; Night’s in White Satin by Elkie Brooks; Jump by Van Halen; We’re Not Gonna Take It by Twisted Sister; What Kind of Fool by All About Eve; The Final Countdown by Europe

### Where Did You Sleep Last Night by Nirvana (folk blues (artist mostly grunge); 333 people's playlists)

- **now** (0%): Black Hole Sun by Soundgarden; Black by Pearl Jam; Would? by Alice in Chains; Californication by Red Hot Chili Peppers; 1979 by The Smashing Pumpkins; Everlong by Foo Fighters; Boulevard of Broken Dreams by Green Day; Karma Police by Radiohead; Nothing Else Matters by Metallica; Killing in the Name by Rage Against the Machine
- **playlist** (1%): Lake of Fire by Nirvana; Would? by Alice in Chains; Rooster by Alice in Chains; Better Man by Pearl Jam; Yellow Ledbetter by Pearl Jam; Black Hole Sun by Soundgarden; Hurt by Johnny Cash; Toxicity by System of a Down; Interstate Love Song by Stone Temple Pilots; Under the Bridge by Red Hot Chili Peppers
- **swapped** (1%): Would? by Alice in Chains; Lake of Fire by Nirvana; Black Hole Sun by Soundgarden; Rooster by Alice in Chains; Better Man by Pearl Jam; Yellow Ledbetter by Pearl Jam; Hurt by Johnny Cash; Toxicity by System of a Down; Everlong by Foo Fighters; Interstate Love Song by Stone Temple Pilots
- **both** (1%): Would? by Alice in Chains; Lake of Fire by Nirvana; Rooster by Alice in Chains; Black Hole Sun by Soundgarden; Yellow Ledbetter by Pearl Jam; Better Man by Pearl Jam; Interstate Love Song by Stone Temple Pilots; Toxicity by System of a Down; Hurt by Johnny Cash; Why Don’t You Get a Job? by The Offspring

### Landslide by Fleetwood Mac (folk (artist mostly soft rock); 371 people's playlists)

- **now** (19%): Wild World by Yusuf; A Horse With No Name by America; Stuck in the Middle With You by Stealers Wheel; Edge of Seventeen by Stevie Nicks; Ooh La La by Faces; Free Fallin’ by Tom Petty; Fire and Rain by James Taylor; You’re So Vain by Carly Simon; American Pie by Don McLean; Hotel California by Eagles
- **playlist** (10%): Go Your Own Way by Fleetwood Mac; Dusk by Genesis; Gypsy by Suzanne Vega; Daydream by The Smashing Pumpkins; Tiny Dancer by Elton John; Vapour Trail by Ride; Summer Breeze by Seals & Crofts; Edge of Seventeen by Stevie Nicks; Fire and Rain by James Taylor; The Longest Time by Billy Joel
- **swapped** (10%): Go Your Own Way by Fleetwood Mac; Dusk by Genesis; Gypsy by Suzanne Vega; Daydream by The Smashing Pumpkins; Tiny Dancer by Elton John; Vapour Trail by Ride; Summer Breeze by Seals & Crofts; Edge of Seventeen by Stevie Nicks; Fire and Rain by James Taylor; The Longest Time by Billy Joel
- **both** (19%): Edge of Seventeen by Stevie Nicks; Fire and Rain by James Taylor; You’re So Vain by Carly Simon; Tiny Dancer by Elton John; Piano Man by Billy Joel; For What It’s Worth by Buffalo Springfield; Me and Julio Down by the Schoolyard by Paul Simon; Wild World by Yusuf; Dusk by Genesis; A Horse With No Name by America

### Going to California by Led Zeppelin (folk (artist mostly hard rock); 257 people's playlists)

- **now** (19%): Wild World by Yusuf; Ooh La La by Faces; Stuck in the Middle With You by Stealers Wheel; Wish You Were Here by Pink Floyd; A Horse With No Name by America; For What It’s Worth by Buffalo Springfield; My Sweet Lord by George Harrison; Hotel California by Eagles; Paranoid by Black Sabbath; Pink Moon by Nick Drake
- **playlist** (1%): Black Dog by Led Zeppelin; California Girls by The Beach Boys; California Love (original version) by 2Pac; Hotel California by Eagles; Free Fallin’ by Tom Petty; Gimme Shelter by The Rolling Stones
- **swapped** (0%): Black Dog by Led Zeppelin; California Girls by The Beach Boys; California Love (original version) by 2Pac; Hotel California by Eagles; Free Fallin’ by Tom Petty; Gimme Shelter by The Rolling Stones; Wish You Were Here by Pink Floyd; Fortunate Son by Creedence Clearwater Revival; Paint It Black by The Rolling Stones; Paranoid by Black Sabbath
- **both** (10%): Hotel California by Eagles; Wild World by Yusuf; California Girls by The Beach Boys; Ooh La La by Faces; Black Dog by Led Zeppelin; Stuck in the Middle With You by Stealers Wheel; California Love (original version) by 2Pac; Wish You Were Here by Pink Floyd; A Horse With No Name by America; For What It’s Worth by Buffalo Springfield

### Midnight by Coldplay (electronic (artist mostly rock); 238 people's playlists)

- **now** (48%): Blood Stutter by Handsome Ghost; Dayvan Cowboy by Boards of Canada; All of the People by Panama Wedding; An Ending (Ascent) by Brian Eno; Alone Again by Betty Who; Papua New Guinea by The Future Sound of London; Say Something by A Great Big World; Silence by Delerium; Sweet Ophelia by Zella Day; Little Fluffy Clouds (Seven Inch MK 1) by The Orb
- **playlist** (18%): True Love by Coldplay; Cut Your Teeth by Kyla La Grange; Waves (Robin Schulz radio edit) by Mr. Probz; Younger (Kygo remix) by Seinabo Sey; Stole the Show by Kygo; Stolen Dance by Milky Chance; Hideaway by Kiesza; Jubel by Klingande; Mess Is Mine by Vance Joy; Rude by MAGIC!
- **swapped** (49%): True Love by Coldplay; Dayvan Cowboy by Boards of Canada; Cut Your Teeth by Kyla La Grange; An Ending (Ascent) by Brian Eno; Waves (Robin Schulz radio edit) by Mr. Probz; Papua New Guinea by The Future Sound of London; Younger (Kygo remix) by Seinabo Sey; Silence by Delerium; Stole the Show by Kygo; Little Fluffy Clouds (Seven Inch MK 1) by The Orb
- **both** (21%): Riptide by Vance Joy; Stay With Me by Sam Smith; Maps by Maroon 5; Thinking Out Loud by Ed Sheeran; Chandelier by Sia; Blood Stutter by Handsome Ghost; Dayvan Cowboy by Boards of Canada; True Love by Coldplay; All of the People by Panama Wedding; An Ending (Ascent) by Brian Eno

### I Can't Stop Loving You by Ray Charles (country (artist mostly soul); 67 people's playlists)

- **now** (8%): The Loco‐Motion by Little Eva; Nothing Compares 2 U by Sinéad O’Connor; I Only Have Eyes for You by The Flamingos; The Twist by Chubby Checker; Will You Love Me Tomorrow by The Shirelles; Crazy by Patsy Cline; Runaround Sue by Dion; When a Man Loves a Woman by Percy Sledge; Cathy’s Clown by The Everly Brothers; Stand by Me by Ben E. King
- **playlist** (0%): 
- **swapped** (2%): A Change Is Gonna Come by Sam Cooke; Respect by Aretha Franklin; (Sittin’ on) The Dock of the Bay by Otis Redding; At Last by Etta James; Johnny B. Goode by Chuck Berry; You Can’t Hurry Love by The Supremes; Superstition by Stevie Wonder; Jailhouse Rock by Elvis Presley; My Girl by The Temptations; What’s Going On by Marvin Gaye
- **both** (8%): The Loco‐Motion by Little Eva; Nothing Compares 2 U by Sinéad O’Connor; I Only Have Eyes for You by The Flamingos; The Twist by Chubby Checker; Will You Love Me Tomorrow by The Shirelles; Crazy by Patsy Cline; Runaround Sue by Dion; When a Man Loves a Woman by Percy Sledge; Cathy’s Clown by The Everly Brothers; Stand by Me by Ben E. King

### Stardust by Willie Nelson (jazz standard (artist mostly country); 21 people's playlists)

- **now** (0%): Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver
- **playlist** (0%): 
- **swapped** (0%): Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver
- **both** (0%): Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver

### Lay Lady Lay by Bob Dylan (country (artist mostly folk); 250 people's playlists)

- **now** (2%): Wild World by Yusuf; The Sound of Silence by Simon & Garfunkel; For What It’s Worth by Buffalo Springfield; Happy Together by The Turtles; It’s Too Late by Carole King; Turn! Turn! Turn! (To Everything There Is a Season) by The Byrds; Helplessly Hoping by Crosby, Stills & Nash; Suzanne by Leonard Cohen; The Night They Drove Old Dixie Down by The Band; Everybody’s Talkin’ (from Midnight Cowboy) by Harry Nilsson
- **playlist** (18%): Stand by Your Man by Tammy Wynette; It’s Too Late by Carole King; Spinning Wheel by Blood, Sweat & Tears; Annie’s Song by John Denver; Walk on the Wild Side (remastered) by Lou Reed; America by Simon & Garfunkel; Jolene by Dolly Parton; Big Yellow Taxi by Joni Mitchell; Heart of Gold by Neil Young; Bridge Over Troubled Water by Simon & Garfunkel
- **swapped** (18%): Stand by Your Man by Tammy Wynette; It’s Too Late by Carole King; Spinning Wheel by Blood, Sweat & Tears; Annie’s Song by John Denver; Heart of Gold by Neil Young; Walk on the Wild Side (remastered) by Lou Reed; America by Simon & Garfunkel; Jolene by Dolly Parton; Big Yellow Taxi by Joni Mitchell; Bridge Over Troubled Water by Simon & Garfunkel
- **both** (9%): It’s Too Late by Carole King; For What It’s Worth by Buffalo Springfield; America by Simon & Garfunkel; Old Man by Neil Young; Big Yellow Taxi by Joni Mitchell; Wild World by Yusuf; Stand by Your Man by Tammy Wynette; The Sound of Silence by Simon & Garfunkel; Spinning Wheel by Blood, Sweat & Tears; Happy Together by The Turtles
