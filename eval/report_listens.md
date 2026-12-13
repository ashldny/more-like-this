# Counting ListenBrainz's listens ourselves

Made by `scripts/evaluate_listens.py`.

## 30 typical songs

| List | Setting | Songs answered | Suggestions each | From our list | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 |  | 62% | 98% | 88% | 73,122 |  |
| counted | power 1.0, 10+ people | 93% | 8.9 | 89% | 67% | 99% | 93% | 118,097 | +0.2% (-5.4% to +5.3%) |
| swapped | power 1.0, 5+ people | 100% | 10.0 | 95% | 65% | 99% | 94% | 105,278 | +3.3% (-1.1% to +7.5%) |
| filled | power 0.75, 5+ people | 100% | 10.0 | 94% | 65% | 100% | 93% | 118,189 | +3.3% (-0.9% to +7.4%) |
| both | power 1.0, 5+ people | 100% | 10.0 | 87% | 65% | 99% | 92% | 92,233 | +2.6% (-1.2% to +6.3%) |

## 21 off-style songs

| List | Setting | Songs answered | Suggestions each | From our list | Genre overlap | Share a genre | Variety | Median artist listeners | Overlap against now (95% interval) |
|---|---|---|---|---|---|---|---|---|---|
| now |  | 100% | 10.0 |  | 19% | 47% | 83% | 82,360 |  |
| counted | power 1.0, 10+ people | 86% | 8.3 | 83% | 12% | 44% | 94% | 103,969 | -8.3% (-14.8% to -2.5%) |
| swapped | power 1.0, 5+ people | 100% | 10.0 | 69% | 21% | 54% | 87% | 116,876 | +2.2% (-0.8% to +5.5%) |
| filled | power 0.75, 5+ people | 100% | 10.0 | 67% | 19% | 51% | 87% | 114,512 | +0.7% (-1.8% to +3.9%) |
| both | power 1.0, 5+ people | 100% | 10.0 | 67% | 14% | 44% | 92% | 77,377 | -4.9% (-8.3% to -2.0%) |

## Every setting: genre overlap

| List | Setting | Typical | Off-style |
|---|---|---|---|
| counted | power 0.0, 3+ people | 56.2% | 8.6% |
| counted | power 0.0, 5+ people | 56.2% | 8.8% |
| counted | power 0.0, 10+ people | 60.4% | 8.8% |
| counted | power 0.25, 3+ people | 59.5% | 9.9% |
| counted | power 0.25, 5+ people | 59.5% | 10.1% |
| counted | power 0.25, 10+ people | 63.0% | 10.2% |
| counted | power 0.5, 3+ people | 63.6% | 11.4% |
| counted | power 0.5, 5+ people | 63.3% | 11.4% |
| counted | power 0.5, 10+ people | 65.9% | 11.6% |
| counted | power 0.75, 3+ people | 64.5% | 10.6% |
| counted | power 0.75, 5+ people | 64.5% | 10.5% |
| counted | power 0.75, 10+ people | 66.5% | 11.3% |
| counted | power 1.0, 3+ people | 64.3% | 13.0% |
| counted | power 1.0, 5+ people | 64.3% | 13.0% |
| counted | power 1.0, 10+ people | 66.8% | 11.9% |
| swapped | power 0.0, 3+ people | 57.2% | 16.0% |
| swapped | power 0.0, 5+ people | 57.2% | 16.4% |
| swapped | power 0.0, 10+ people | 58.8% | 17.4% |
| swapped | power 0.25, 3+ people | 60.4% | 17.6% |
| swapped | power 0.25, 5+ people | 60.4% | 18.0% |
| swapped | power 0.25, 10+ people | 61.0% | 18.8% |
| swapped | power 0.5, 3+ people | 64.5% | 19.1% |
| swapped | power 0.5, 5+ people | 64.6% | 19.5% |
| swapped | power 0.5, 10+ people | 64.2% | 20.2% |
| swapped | power 0.75, 3+ people | 65.0% | 18.5% |
| swapped | power 0.75, 5+ people | 65.3% | 19.1% |
| swapped | power 0.75, 10+ people | 64.1% | 20.2% |
| swapped | power 1.0, 3+ people | 64.8% | 20.5% |
| swapped | power 1.0, 5+ people | 65.5% | 20.7% |
| swapped | power 1.0, 10+ people | 64.5% | 21.0% |
| filled | power 0.0, 3+ people | 57.2% | 16.0% |
| filled | power 0.0, 5+ people | 57.6% | 16.5% |
| filled | power 0.0, 10+ people | 58.6% | 16.5% |
| filled | power 0.25, 3+ people | 60.4% | 17.6% |
| filled | power 0.25, 5+ people | 60.6% | 18.1% |
| filled | power 0.25, 10+ people | 60.7% | 18.0% |
| filled | power 0.5, 3+ people | 64.5% | 19.1% |
| filled | power 0.5, 5+ people | 64.8% | 19.6% |
| filled | power 0.5, 10+ people | 63.9% | 19.4% |
| filled | power 0.75, 3+ people | 65.0% | 18.5% |
| filled | power 0.75, 5+ people | 65.5% | 19.2% |
| filled | power 0.75, 10+ people | 63.9% | 19.4% |
| filled | power 1.0, 3+ people | 64.8% | 20.5% |
| filled | power 1.0, 5+ people | 65.7% | 20.9% |
| filled | power 1.0, 10+ people | 64.3% | 20.1% |
| both | power 0.0, 3+ people | 58.2% | 10.3% |
| both | power 0.0, 5+ people | 58.2% | 10.6% |
| both | power 0.0, 10+ people | 59.7% | 11.2% |
| both | power 0.25, 3+ people | 61.2% | 10.1% |
| both | power 0.25, 5+ people | 61.3% | 10.6% |
| both | power 0.25, 10+ people | 61.9% | 11.2% |
| both | power 0.5, 3+ people | 63.0% | 10.2% |
| both | power 0.5, 5+ people | 63.1% | 10.8% |
| both | power 0.5, 10+ people | 62.6% | 11.2% |
| both | power 0.75, 3+ people | 64.1% | 11.8% |
| both | power 0.75, 5+ people | 64.3% | 12.3% |
| both | power 0.75, 10+ people | 63.7% | 12.4% |
| both | power 1.0, 3+ people | 64.5% | 13.2% |
| both | power 1.0, 5+ people | 64.7% | 13.6% |
| both | power 1.0, 10+ people | 63.2% | 12.6% |

## People's own ratings

144 rated suggestions for 12 songs, 533 pairs rated differently.

| Order | Right way round | Against now (95% interval) |
|---|---|---|
| now | 60% | |
| counted, power 0.0 | 58% | -2% (-13% to +12%) |
| counted, power 0.25 | 60% | +0% (-12% to +14%) |
| counted, power 0.5 | 62% | +2% (-10% to +16%) |
| counted, power 0.75 | 63% | +3% (-10% to +17%) |
| counted, power 1.0 | 62% | +2% (-11% to +14%) |

Per song (now / counted with power 0.5), people who played it:

- Heavy by The Marías: 74% / 84%, 332 people, 11 of 14 rated songs played with it
- All I Need to Hear by The 1975: 79% / 60%, 141 people, 2 of 18 rated songs played with it
- YUKON by Justin Bieber: nan% / nan%, 201 people, 2 of 2 rated songs played with it
- 3 Strikes by Terror Jr: 75% / 51%, 81 people, 1 of 14 rated songs played with it
- LEFT RIGHT by XG: 47% / 78%, 125 people, 9 of 14 rated songs played with it
- 365 by Charli xcx: 40% / 44%, 621 people, 14 of 14 rated songs played with it
- Ripples by beabadoobee: 38% / 75%, 113 people, 5 of 10 rated songs played with it
- I Wanna Be Yours by Arctic Monkeys: 65% / 54%, 1275 people, 14 of 14 rated songs played with it
- Hold Me Down by Daniel Caesar: 33% / 50%, 134 people, 6 of 10 rated songs played with it
- ALL I WANNA DO by Jay Park: nan% / nan%, 47 people, 1 of 6 rated songs played with it
- Iris by Goo Goo Dolls: 58% / 75%, 1425 people, 14 of 14 rated songs played with it
- One More Time by Daft Punk: 64% / 50%, 1210 people, 14 of 14 rated songs played with it

## What each suggests

### Jolene by Dolly Parton

- **now**: Take Me Home, Country Roads by John Denver; The Gambler by Kenny Rogers; Wild World by Yusuf; You’re So Vain by Carly Simon; Ain’t No Sunshine by Bill Withers; The Devil Went Down to Georgia by The Charlie Daniels Band; Dream a Little Dream of Me by Cass Elliot; King of the Road by Roger Miller; Son of a Preacher Man by Dusty Springfield; Crazy by Patsy Cline
- **counted**: Mammas Don’t Let Your Babies Grow Up to Be Cowboys by Waylon Jennings & Willie Nelson; The Gambler by Kenny Rogers; You’re So Vain by Carly Simon; Take Me Home, Country Roads (Original Version) by John Denver; Folsom Prison Blues by Johnny Cash; Maggie May by Rod Stewart; Me and Bobby McGee by Janis Joplin; I Walk the Line (single version) by Johnny Cash; Wild World by Yusuf; Big Iron by Marty Robbins
- **swapped**: The Gambler by Kenny Rogers; Mammas Don’t Let Your Babies Grow Up to Be Cowboys by Waylon Jennings & Willie Nelson; Stand by Your Man by Tammy Wynette; Jolene by The White Stripes; Should’ve Been a Cowboy by Toby Keith; Walkin’ After Midnight by Patsy Cline; JOLENE by Beyoncé; On the Road Again by Willie Nelson; Crazy by Patsy Cline; Man in Black by Johnny Cash
- **filled**: The Gambler by Kenny Rogers; Mammas Don’t Let Your Babies Grow Up to Be Cowboys by Waylon Jennings & Willie Nelson; Jolene by The White Stripes; Take Me Home, Country Roads by John Denver; Should’ve Been a Cowboy by Toby Keith; Stand by Your Man by Tammy Wynette; You’re So Vain by Carly Simon; Crazy by Patsy Cline; On the Road Again by Willie Nelson; Rich Girl by Hall & Oates
- **both**: The Gambler by Kenny Rogers; You’re So Vain by Carly Simon; Take Me Home, Country Roads by John Denver; Crazy by Patsy Cline; Wild World by Yusuf; Ain’t No Sunshine by Bill Withers; Maggie May by Rod Stewart; Mammas Don’t Let Your Babies Grow Up to Be Cowboys by Waylon Jennings & Willie Nelson; Stand by Your Man by Tammy Wynette; Jolene by The White Stripes

### Ring of Fire by Johnny Cash

- **now**: Highwayman by The Highwaymen; Crazy by Patsy Cline; King of the Road by Roger Miller; Louie Louie by The Kingsmen; In the Still of the Night by The Five Satins; Great Balls of Fire by Jerry Lee Lewis; Sixteen Tons by Tennessee Ernie Ford; Big Iron by Marty Robbins; Take Me Home, Country Roads by John Denver; For What It’s Worth by Buffalo Springfield
- **counted**: Crazy by Patsy Cline; Girl From the North Country by Bob Dylan; Big Iron by Marty Robbins; Take Me Home, Country Roads (Original Version) by John Denver; Jolene by Dolly Parton; For What It’s Worth by Buffalo Springfield; American Pie by Don McLean; Paint It Black by The Rolling Stones; Fortunate Son by Creedence Clearwater Revival; Every Breath You Take by The Police
- **swapped**: Stand by Your Man by Tammy Wynette; Crazy by Patsy Cline; King of the Road by Roger Miller; The Master’s Call by Marty Robbins; El Paso by Marty Robbins; Sixteen Tons by Tennessee Ernie Ford; Girl From the North Country by Bob Dylan; Roll Over Beethoven by Chuck Berry; Blue Eyes Crying in the Rain by Willie Nelson; On the Road Again - Live at Austin, Texas - Fall 1979 by Willie Nelson
- **filled**: Crazy by Patsy Cline; Stand by Your Man by Tammy Wynette; King of the Road by Roger Miller; The Master’s Call by Marty Robbins; El Paso by Marty Robbins; Girl From the North Country by Bob Dylan; Sixteen Tons by Tennessee Ernie Ford; Roll Over Beethoven by Chuck Berry; On the Road Again - Live at Austin, Texas - Fall 1979 by Willie Nelson; Blue Eyes Crying in the Rain by Willie Nelson
- **both**: Crazy by Patsy Cline; King of the Road by Roger Miller; Sixteen Tons by Tennessee Ernie Ford; Great Balls of Fire by Jerry Lee Lewis; El Paso by Marty Robbins; Take Me Home, Country Roads by John Denver; The Gambler by Kenny Rogers; On The Road Again by Willie Nelson; Jolene by Dolly Parton; Mr. Tambourine Man by The Byrds

### Slow Burn by Kacey Musgraves

- **now**: Light On by Maggie Rogers; Nobody by Mitski; The Bones by Maren Morris; So Hot You’re Hurting My Feelings by Caroline Polachek; Juice by Lizzo; MALAMENTE (Cap.1: Augurio) by ROSALÍA; Say It by Maggie Rogers; Andromeda by Weyes Blood; July by Noah Cyrus; 7 rings by Ariana Grande
- **counted**: 
- **swapped**: Alaska by Maggie Rogers; She Calls Me Back by Noah Kahan; Neon Moon by Brooks & Dunn; Motion Sickness by Phoebe Bridgers; Solar Power by Lorde; So Good at Being in Trouble by Unknown Mortal Orchestra; You Need to Calm Down by Taylor Swift; Venice Bitch by Lana Del Rey; ceilings by Lizzy McAlpine; Kyoto by Phoebe Bridgers
- **filled**: Alaska by Maggie Rogers; She Calls Me Back by Noah Kahan; Neon Moon by Brooks & Dunn; Motion Sickness by Phoebe Bridgers; Solar Power by Lorde; So Good at Being in Trouble by Unknown Mortal Orchestra; You Need to Calm Down by Taylor Swift; Venice Bitch by Lana Del Rey; ceilings by Lizzy McAlpine; Kyoto by Phoebe Bridgers
- **both**: Alaska by Maggie Rogers; Light On by Maggie Rogers; She Calls Me Back by Noah Kahan; Nobody by Mitski; Neon Moon by Brooks & Dunn; The Bones by Maren Morris; Motion Sickness by Phoebe Bridgers; So Hot You’re Hurting My Feelings by Caroline Polachek; Solar Power by Lorde; Juice by Lizzo

### Karma Police by Radiohead

- **now**: Where Is My Mind? by Pixies; Song 2 by Blur; Bitter Sweet Symphony by The Verve; Losing My Religion by R.E.M.; 1979 by The Smashing Pumpkins; Fade Into You by Mazzy Star; Black Hole Sun by Soundgarden; Wonderwall by Oasis; Everlong by Foo Fighters; Loser by Beck
- **counted**: Where Is My Mind? by Pixies; The Thing by Pixies; Sex and Candy by Marcy Playground; If You Tolerate This Your Children Will Be Next by Manic Street Preachers; 1979 by The Smashing Pumpkins; Lucky Man by The Verve; Loser by Beck; Society by Eddie Vedder; No Rain by Blind Melon; My Friends by Red Hot Chili Peppers
- **swapped**: Where Is My Mind? by Pixies; The Thing by Pixies; Sex and Candy by Marcy Playground; 1979 by The Smashing Pumpkins; Talk Tonight by Oasis; Loser by Beck; If You Tolerate This Your Children Will Be Next by Manic Street Preachers; Change (live) by Blind Melon; Lucky Man by The Verve; Society by Eddie Vedder
- **filled**: Where Is My Mind? by Pixies; 1979 by The Smashing Pumpkins; Loser by Beck; Song 2 by Blur; Everlong by Foo Fighters; Black Hole Sun by Soundgarden; Buddy Holly by Weezer; Heart‐Shaped Box by Nirvana; Someday by The Strokes; No Rain by Blind Melon
- **both**: Where Is My Mind? by Pixies; 1979 by The Smashing Pumpkins; Loser by Beck; Buddy Holly by Weezer; Song 2 by Blur; The Thing by Pixies; Bitter Sweet Symphony by The Verve; Sex and Candy by Marcy Playground; Losing My Religion by R.E.M.; Fade Into You by Mazzy Star

### Smells Like Teen Spirit by Nirvana

- **now**: Black Hole Sun by Soundgarden; Killing in the Name by Rage Against the Machine; Song 2 by Blur; Everlong by Foo Fighters; Seven Nation Army by The White Stripes; Wonderwall by Oasis; Zombie by The Cranberries; No Rain by Blind Melon; Enter Sandman by Metallica; Basket Case by Green Day
- **counted**: Song 2 by Blur; Give It Away by Red Hot Chili Peppers; Under the Bridge by Red Hot Chili Peppers; Black Hole Sun by Soundgarden; Self Esteem by The Offspring; Jeremy by Pearl Jam; Basket Case by Green Day; Alive by Pearl Jam; Plush by Stone Temple Pilots; Loser by Beck
- **swapped**: Black Hole Sun by Soundgarden; Song 2 by Blur; Give It Away by Red Hot Chili Peppers; Under the Bridge by Red Hot Chili Peppers; Self Esteem by The Offspring; Jeremy by Pearl Jam; Basket Case by Green Day; Alive by Pearl Jam; Plush by Stone Temple Pilots; Loser by Beck
- **filled**: Black Hole Sun by Soundgarden; Song 2 by Blur; Everlong by Foo Fighters; Under the Bridge by Red Hot Chili Peppers; Basket Case by Green Day; Wonderwall (Remastered) by Oasis; Killing in the Name by Rage Against the Machine; Other Side by Red Hot Chili Peppers; Creep by Radiohead; Self Esteem by The Offspring
- **both**: Black Hole Sun by Soundgarden; Song 2 by Blur; Killing in the Name by Rage Against the Machine; Wonderwall by Oasis; Everlong by Foo Fighters; Basket Case by Green Day; Seven Nation Army by The White Stripes; Under the Bridge by Red Hot Chili Peppers; Alive by Pearl Jam; Zombie by The Cranberries

### Dreams by Fleetwood Mac

- **now**: Stuck in the Middle With You by Stealers Wheel; A Horse With No Name by America; Hotel California by Eagles; Edge of Seventeen by Stevie Nicks; Baby Come Back by Player; Everybody Wants to Rule the World by Tears for Fears; Sultans of Swing by Dire Straits; You’re So Vain by Carly Simon; My Sweet Lord by George Harrison; Don’t Stop Believin’ by Journey
- **counted**: Sara Smile by Daryl Hall & John Oates; Listen to the Music by The Doobie Brothers; Rich Girl by Hall & Oates; Edge of Seventeen by Stevie Nicks; Ventura Highway by America; Right Down the Line by Gerry Rafferty; Wild World by Yusuf; Sister Golden Hair by America; Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John; 50 Ways to Leave Your Lover by Paul Simon
- **swapped**: Sara Smile by Daryl Hall & John Oates; Listen to the Music by The Doobie Brothers; Rich Girl by Hall & Oates; Edge of Seventeen by Stevie Nicks; Ventura Highway by America; Right Down the Line by Gerry Rafferty; Wild World by Yusuf; Sister Golden Hair by America; Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John; 50 Ways to Leave Your Lover by Paul Simon
- **filled**: Listen to the Music by The Doobie Brothers; Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John; Edge of Seventeen by Stevie Nicks; Ventura Highway by America; Right Down the Line by Gerry Rafferty; Wild World by Yusuf; Tiny Dancer by Elton John; Sister Golden Hair by America; For What It’s Worth by Buffalo Springfield; Take It Easy by Eagles
- **both**: Edge of Seventeen by Stevie Nicks; Ventura Highway by America; Stuck in the Middle With You by Stealers Wheel; You’re So Vain by Carly Simon; Take It Easy by Eagles; My Sweet Lord by George Harrison; Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John; For What It’s Worth by Buffalo Springfield; Brown Eyed Girl by Van Morrison; Have You Ever Seen the Rain? by Creedence Clearwater Revival

### Wonderwall by Oasis

- **now**: Bitter Sweet Symphony by The Verve; Song 2 by Blur; What’s My Age Again? by blink‐182; What’s Up by 4 Non Blondes; Losing My Religion by R.E.M.; No Rain by Blind Melon; Two Princes by Spin Doctors; Save Tonight by Eagle‐Eye Cherry; Smells Like Teen Spirit by Nirvana; Zombie by The Cranberries
- **counted**: Bitter Sweet Symphony by The Verve; Mr. Jones by Counting Crows; Under the Bridge by Red Hot Chili Peppers; Crash Into Me by Dave Matthews Band; Closing Time by Semisonic; Losing My Religion by R.E.M.; Why Does It Always Rain on Me? by Travis; Country House by Blur; Zombie by The Cranberries; Save Tonight by Eagle‐Eye Cherry
- **swapped**: Bitter Sweet Symphony by The Verve; Mr. Jones by Counting Crows; Under the Bridge by Red Hot Chili Peppers; Losing My Religion by R.E.M.; Chariot (stripped version) by Gavin DeGraw; Crash Into Me by Dave Matthews Band; Closing Time by Semisonic; Why Does It Always Rain on Me? by Travis; Country House by Blur; Life is a Highway by Tom Cochrane
- **filled**: Bitter Sweet Symphony by The Verve; Losing My Religion by R.E.M.; Under the Bridge by Red Hot Chili Peppers; Smells Like Teen Spirit by Nirvana; Mr. Jones by Counting Crows; Song 2 by Blur; Zombie by The Cranberries; Californication by Red Hot Chili Peppers; 1979 by The Smashing Pumpkins; Iris by Goo Goo Dolls
- **both**: Bitter Sweet Symphony by The Verve; Losing My Religion by R.E.M.; Closing Time by Semisonic; Song 2 by Blur; Save Tonight by Eagle‐Eye Cherry; Mr. Jones by Counting Crows; Under the Bridge by Red Hot Chili Peppers; Zombie by The Cranberries; Torn by Natalie Imbruglia; No Rain by Blind Melon

### Master of Puppets by Metallica

- **now**: Symphony of Destruction by Megadeth; Cowboys From Hell by Pantera; Raining Blood by Slayer; Ace of Spades by Motörhead; Walk by Pantera; Breaking the Law by Judas Priest; Paranoid by Black Sabbath; The Trooper by Iron Maiden; Holy Diver by Dio; The Number of the Beast by Iron Maiden
- **counted**: Raining Blood by Slayer; Angel of Death by Slayer; Symphony of Destruction by Megadeth; Madhouse by Anthrax; Walk by Pantera; Cowboys From Hell by Pantera; Painkiller by Judas Priest; Holy Wars… The Punishment Due by Megadeth; Ace of Spades by Motörhead; Breaking the Law by Judas Priest
- **swapped**: Raining Blood by Slayer; Symphony of Destruction by Megadeth; Angel of Death by Slayer; Cowboys From Hell by Pantera; Madhouse by Anthrax; Walk by Pantera; Breaking the Law by Judas Priest; Painkiller by Judas Priest; Holy Wars… The Punishment Due by Megadeth; Ace of Spades by Motörhead
- **filled**: Symphony of Destruction by Megadeth; Raining Blood by Slayer; Cowboys From Hell by Pantera; Walk by Pantera; Angel of Death by Slayer; Breaking the Law by Judas Priest; Painkiller by Judas Priest; Paranoid by Black Sabbath; Holy Wars… The Punishment Due by Megadeth; Ace of Spades by Motörhead
- **both**: Symphony of Destruction by Megadeth; Raining Blood by Slayer; Cowboys From Hell by Pantera; Walk by Pantera; Ace of Spades by Motörhead; Angel of Death by Slayer; Breaking the Law by Judas Priest; Painkiller by Judas Priest; Paranoid by Black Sabbath; Holy Diver by Dio

### Blitzkrieg Bop by Ramones

- **now**: Anarchy in the U.K. by Sex Pistols; Blank Generation by Richard Hell & the Voidoids; Sonic Reducer by Dead Boys; Amoeba by Adolescents; London Calling by The Clash; Cherry Bomb by The Runaways; What’s My Age Again? by blink‐182; Alternative Ulster by Stiff Little Fingers; God Save the Queen by Sex Pistols; Teenage Kicks by The Undertones
- **counted**: Kick Out The Jams by MC5; Anarchy in the U.K. by Sex Pistols; God Save the Queen by Sex Pistols; White Riot by The Clash; Ever Fallen in Love (With Someone You Shouldn’t’ve) by Buzzcocks; Minor Threat by Minor Threat; California über alles by Dead Kennedys; London Calling by The Clash; Time Bomb by Rancid; Ace of Spades by Motörhead
- **swapped**: Anarchy in the U.K. by Sex Pistols; Kick Out The Jams by MC5; God Save the Queen by Sex Pistols; White Riot by The Clash; Fight Like a Brave by The Red Hot Chili Peppers; Ever Fallen in Love (With Someone You Shouldn’t’ve) by Buzzcocks; Minor Threat by Minor Threat; Amoeba by Adolescents; London Calling by The Clash; I’m the One by Descendents
- **filled**: Anarchy in the U.K. by Sex Pistols; London Calling by The Clash; God Save the Queen by Sex Pistols; Kick Out The Jams by MC5; Ever Fallen in Love (With Someone You Shouldn’t’ve) by Buzzcocks; White Riot by The Clash; Minor Threat by Minor Threat; California über alles by Dead Kennedys; Ace of Spades by Motörhead; Amoeba by Adolescents
- **both**: Anarchy in the U.K. by Sex Pistols; Amoeba by Adolescents; God Save the Queen by Sex Pistols; London Calling by The Clash; Ever Fallen in Love (With Someone You Shouldn’t’ve) by Buzzcocks; Personality Crisis by New York Dolls; Neat Neat Neat by The Damned; California über alles by Dead Kennedys; Time Bomb by Rancid; Ace of Spades by Motörhead

### Johnny B. Goode by Chuck Berry

- **now**: Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; Tutti Frutti by Little Richard; La bamba by Ritchie Valens; Runaway by Del Shannon; Green Onions by Booker T. & the MG’s; Louie Louie by The Kingsmen; C’mon Everybody by Eddie Cochran; Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps; Good Golly Miss Molly by Little Richard
- **counted**: (We’re Gonna) Rock Around the Clock by Bill Haley and His Comets; Jailhouse Rock by Elvis Presley; Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; Good Golly Miss Molly by Little Richard; That'll Be the Day by Buddy Holly & The Crickets; Hound Dog by Elvis Presley; La bamba by Ritchie Valens; Tutti Frutti by Little Richard; Tequila by The Champs
- **swapped**: Jailhouse Rock by Elvis Presley; Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; (We’re Gonna) Rock Around the Clock by Bill Haley and His Comets; Tutti Frutti by Little Richard; Good Golly Miss Molly by Little Richard; That'll Be the Day by Buddy Holly & The Crickets; Hound Dog by Elvis Presley; La bamba by Ritchie Valens; Let’s Twist Again by Chubby Checker
- **filled**: Jailhouse Rock by Elvis Presley; Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; (We’re Gonna) Rock Around the Clock by Bill Haley and His Comets; Tutti Frutti by Little Richard; Hound Dog by Elvis Presley; That'll Be the Day by Buddy Holly & The Crickets; Good Golly Miss Molly by Little Richard; La bamba by Ritchie Valens; (I Can’t Get No) Satisfaction by The Rolling Stones
- **both**: Great Balls of Fire by Jerry Lee Lewis; Summertime Blues by Eddie Cochran; Tutti Frutti by Little Richard; La bamba by Ritchie Valens; Jailhouse Rock by Elvis Presley; Good Golly Miss Molly by Little Richard; Rock Around the Clock by Bill Haley and His Comets; Let’s Twist Again by Chubby Checker; Respect by Aretha Franklin; The Twist by Chubby Checker

### Billie Jean by Michael Jackson

- **now**: Take On Me by a‐ha; No One by Alicia Keys; Maniac by Michael Sembello; Scream by Usher; Never Gonna Give You Up by Rick Astley; Forever by Chris Brown; Africa by Toto; Milkshake by Kelis; Self Control by Laura Branigan; I Will Always Love You by Whitney Houston
- **counted**: Call Me by Go West; Kiss the Dirt (Falling Down the Mountain) by INXS; I Wanna Dance With Somebody by Whitney Houston; Sweet Dreams (Are Made of This) by Eurythmics; Never Can Say Goodbye by The Jackson 5; I’ll Be There by The Jackson 5; Stayin’ Alive by Bee Gees; Girls Just Want to Have Fun by Cyndi Lauper; Footloose by Kenny Loggins; Wake Me Up Before You Go‐Go by Wham!
- **swapped**: Call Me by Go West; No One by Alicia Keys; Kiss the Dirt (Falling Down the Mountain) by INXS; Scream by Usher; PACK IT UP by CORTIS; Forever by Chris Brown; I Wanna Dance With Somebody by Whitney Houston; Milkshake by Kelis; Sweet Dreams (Are Made of This) by Eurythmics; I Will Always Love You by Whitney Houston
- **filled**: Sweet Dreams (Are Made of This) by Eurythmics; No One by Alicia Keys; Call Me by Go West; Scream by Usher; Stayin’ Alive by Bee Gees; Forever by Chris Brown; Take On Me by a‐ha; I Wanna Dance With Somebody by Whitney Houston; Milkshake by Kelis; Kiss the Dirt (Falling Down the Mountain) by INXS
- **both**: Take On Me by a‐ha; I Wanna Dance With Somebody (Who Loves Me) by Whitney Houston; Wake Me Up Before You Go‐Go by Wham!; Self Control by Laura Branigan; Maniac by Michael Sembello; Sweet Dreams (Are Made of This) by Eurythmics; Footloose by Kenny Loggins; Girls Just Want to Have Fun by Cyndi Lauper; Stayin’ Alive by Bee Gees; Karma Chameleon by Culture Club

### Blinding Lights by The Weeknd

- **now**: Dance Monkey by Tones and I; Enjoy the Silence by Depeche Mode; Don’t Start Now by Dua Lipa; Sweet Dreams (Are Made of This) by Eurythmics; Roses (Imanbek remix) by SAINt JHN; It’s a Sin by Pet Shop Boys; Levitating by Dua Lipa; Falling by Trevor Daniel; Tainted Love by Soft Cell; ROXANNE by Arizona Zervas
- **counted**: Blueberry Faygo by Lil Mosey; Roses (Imanbek remix) by SAINt JHN; Watermelon Sugar by Harry Styles; Dance Monkey by Tones and I; Falling by Trevor Daniel; Sunday Best by Surfaces; Don’t Start Now by Dua Lipa; Rare by Selena Gomez; Salt by Ava Max; Toosie Slide by Drake
- **swapped**: Blueberry Faygo by Lil Mosey; Enjoy the Silence by Depeche Mode; Roses (Imanbek remix) by SAINt JHN; Sweet Dreams (Are Made of This) by Eurythmics; Watermelon Sugar by Harry Styles; It’s a Sin by Pet Shop Boys; Dance Monkey by Tones and I; Tainted Love by Soft Cell; Falling by Trevor Daniel; Forever Young by Alphaville
- **filled**: Watermelon Sugar by Harry Styles; Enjoy the Silence by Depeche Mode; Levitating by Dua Lipa; Don’t Start Now by Dua Lipa; Sweet Dreams (Are Made of This) by Eurythmics; Roses (Imanbek remix) by SAINt JHN; It’s a Sin by Pet Shop Boys; Dance Monkey by Tones and I; Tainted Love by Soft Cell; Forever Young by Alphaville
- **both**: Dance Monkey by Tones and I; Roses (Imanbek remix) by SAINt JHN; Don’t Start Now by Dua Lipa; Watermelon Sugar by Harry Styles; Falling by Trevor Daniel; Blueberry Faygo by Lil Mosey; Sunday Best by Surfaces; Levitating by Dua Lipa; ROXANNE by Arizona Zervas; Circles by Post Malone

### Shake It Off by Taylor Swift

- **now**: All About That Bass by Meghan Trainor; Rude by MAGIC!; Cake by the Ocean by DNCE; Cool Kids by Echosmith; Work From Home by Fifth Harmony feat. Ty Dolla $ign; Classic by MKTO; Best Day of My Life by American Authors; Am I Wrong by Nico & Vinz; Budapest by George Ezra; Riptide by Vance Joy
- **counted**: All About That Bass by Meghan Trainor; Roar by Katy Perry; Party in the USA by Miley Cyrus; Bang Bang by Jessie J; CAN’T STOP THE FEELING! by Justin Timberlake; Starships by Nicki Minaj; What Makes You Beautiful by One Direction; Try Everything by Shakira; Anaconda by Nicki Minaj; Hot n Cold by Katy Perry
- **swapped**: All About That Bass by Meghan Trainor; Katchi (Ofenbach vs. Nick Waterhouse) by Ofenbach & Nick Waterhouse; Roar by Katy Perry; Party in the USA by Miley Cyrus; Shout Out to My Ex by Little Mix; Ghost by Ella Henderson; Bang Bang by Jessie J; CAN’T STOP THE FEELING! by Justin Timberlake; Don't Tell 'em by Jeremih; Starships by Nicki Minaj
- **filled**: All About That Bass by Meghan Trainor; Roar by Katy Perry; Party in the USA by Miley Cyrus; Call Me Maybe by Carly Rae Jepsen; Starships by Nicki Minaj; What Makes You Beautiful by One Direction; Bang Bang by Jessie J; Hot n Cold by Katy Perry; CAN’T STOP THE FEELING! by Justin Timberlake; Happy (From Despicable Me 2) by Pharrell Williams
- **both**: All About That Bass by Meghan Trainor; Work From Home by Fifth Harmony feat. Ty Dolla $ign; Rude by MAGIC!; Katchi (Ofenbach vs. Nick Waterhouse) by Ofenbach & Nick Waterhouse; Cake by the Ocean by DNCE; Roar by Katy Perry; Cool Kids by Echosmith; Party in the USA by Miley Cyrus; Shout Out to My Ex by Little Mix; Classic by MKTO

### Fade Into You by Mazzy Star

- **now**: Apocalypse by Cigarettes After Sex; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; Motion Sickness by Phoebe Bridgers; Alison by Slowdive; Duvet by bôa; The Night We Met by Lord Huron; Cherry‐Coloured Funk by Cocteau Twins; Here’s Where the Story Ends by The Sundays; Where Is My Mind? by Pixies; When the Sun Hits by Slowdive
- **counted**: Love Songs on the Radio by Mojave 3; In My Room by Chance Peña; Real Love Baby by Father John Misty; Only in My Dreams by The Marías; Rosyln by Bon Iver & St. Vincent; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; You’re Not the Only One I Know by The Sundays; Andromeda by Weyes Blood; Myth by Beach House; someday i’ll get it by Alek Olsen
- **swapped**: Love Songs on the Radio by Mojave 3; Life Goes On by The Sundays; In My Room by Chance Peña; Real Love Baby by Father John Misty; Only in My Dreams by The Marías; Rosyln by Bon Iver & St. Vincent; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; In Your Room by Airiel; You’re Not the Only One I Know by The Sundays; Andromeda by Weyes Blood
- **filled**: Wicked Game by Chris Isaak; Linger by The Cranberries; Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; Love Songs on the Radio by Mojave 3; Real Love Baby by Father John Misty; When the Sun Hits by Slowdive; Apocalypse by Cigarettes After Sex; Between the Bars by Elliott Smith; Myth by Beach House; Space Song by Beach House
- **both**: Nothing’s Gonna Hurt You Baby by Cigarettes After Sex; Wicked Game by Chris Isaak; Just Like Honey by The Jesus and Mary Chain; Cherry‐Coloured Funk by Cocteau Twins; Between the Bars by Elliott Smith; Linger by The Cranberries; Apocalypse by Cigarettes After Sex; Love Songs on the Radio by Mojave 3; Life Goes On by The Sundays; Motion Sickness by Phoebe Bridgers

### Teardrop by Massive Attack

- **now**: In the Waiting Line by Zero 7; Glory Box by Portishead; Roads by Portishead; Breathe by Télépopmusik; The Sea by Morcheeba; 6 Underground by Sneaker Pimps; Lebanese Blonde by Thievery Corporation; Porcelain by Moby; Hell Is Round the Corner by Tricky; You Wish by Nightmares on Wax
- **counted**: The Sea by Morcheeba; 6 Underground by Sneaker Pimps; Otherwise by Morcheeba; Breathe by Télépopmusik; In the Waiting Line by Zero 7; Hell Is Round the Corner by Tricky; Górecki by Lamb; Angelica by Lamb; Roads by Portishead; A Grand Love Theme by Kid Loco
- **swapped**: The Sea by Morcheeba; In the Waiting Line by Zero 7; 6 Underground by Sneaker Pimps; Hell Is Round the Corner by Tricky; Otherwise by Morcheeba; Breathe by Télépopmusik; Roads by Portishead; Górecki by Lamb; Angelica by Lamb; Lebanese Blonde by Thievery Corporation
- **filled**: The Sea by Morcheeba; In the Waiting Line by Zero 7; Roads by Portishead; 6 Underground by Sneaker Pimps; Hell Is Round the Corner by Tricky; Glory Box by Portishead; Lebanese Blonde by Thievery Corporation; Breathe by Télépopmusik; All I Need by Air; Otherwise by Morcheeba
- **both**: The Sea by Morcheeba; In the Waiting Line by Zero 7; Breathe by Télépopmusik; 6 Underground by Sneaker Pimps; Roads by Portishead; Hell Is Round the Corner by Tricky; Glory Box by Portishead; Lebanese Blonde by Thievery Corporation; You Wish by Nightmares on Wax; All I Need by Air

### One More Time by Daft Punk

- **now**: D.A.N.C.E. by Justice; Lady (Hear Me Tonight) by Modjo; Safe and Sound by Capital Cities; Move Your Feet by Junior Senior; Nightcall by Kavinsky & Lovefoxxx; Crazy by Gnarls Barkley; Blinding Lights by The Weeknd; Walking on a Dream by Empire of the Sun; Genesis by Justice; Hey Ya! by OutKast
- **counted**: Music Takes You Back by Modjo; Music Sounds Better With You by Stardust; Lady (Hear Me Tonight) by Modjo; Call on Me (radio edit) by Eric Prydz; I Got U by Duke Dumont; Lola's Theme by Shapeshifters; One by Swedish House Mafia; D.A.N.C.E. by Justice; I Feel It Coming by The Weeknd; Kangaroo Court by Capital Cities
- **swapped**: Music Takes You Back by Modjo; Music Sounds Better With You by Stardust; Lady (Hear Me Tonight) by Modjo; Call on Me (radio edit) by Eric Prydz; I Got U by Duke Dumont; Love Generation by Bob Sinclar; My My My by Armand van Helden; D.A.N.C.E. by Justice; Lola's Theme by Shapeshifters; House of Jealous Lovers by The Rapture
- **filled**: Music Takes You Back by Modjo; Lady (Hear Me Tonight) by Modjo; D.A.N.C.E. by Justice; Music Sounds Better With You by Stardust; Call on Me (radio edit) by Eric Prydz; Hey Boy Hey Girl by The Chemical Brothers; I Feel It Coming by The Weeknd; I Got U by Duke Dumont; Right Here, Right Now by Fatboy Slim; Feel So Close by Calvin Harris
- **both**: Lady (Hear Me Tonight) by Modjo; D.A.N.C.E. by Justice; Move Your Feet by Junior Senior; Hey Boy Hey Girl by The Chemical Brothers; Music Takes You Back by Modjo; Safe and Sound by Capital Cities; Music Sounds Better With You by Stardust; Call on Me (radio edit) by Eric Prydz; Nightcall by Kavinsky & Lovefoxxx; I Got U by Duke Dumont

### Windowlicker by Aphex Twin

- **now**: I Wanna Be Your STD by Jimmy Edgar; LFO (Leeds Warehouse mix) by LFO; Roygbiv by Boards of Canada; I Love Acid by Luke Vibert; My Red Hot Car by Squarepusher; Eyen by Plaid feat. Benet Walsh; Polygon Window by Polygon Window; Atlas by Battles; Dayvan Cowboy by Boards of Canada; Herzog by Clark
- **counted**: Roygbiv by Boards of Canada; Dayvan Cowboy by Boards of Canada
- **swapped**: LFO by LFO; Roygbiv by Boards of Canada; Everything You Do Is a Balloon by Boards of Canada; Eutow by Autechre; Atlas by Battles; Beep Street by Squarepusher; Papua New Guinea (Hybrid full length mix) by The Future Sound of London; Breathe by Télépopmusik; Building Steam With a Grain of Salt by DJ Shadow; Archangel by Burial
- **filled**: Dayvan Cowboy by Boards of Canada; Roygbiv by Boards of Canada; LFO by LFO; Eutow by Autechre; Atlas by Battles; Beep Street by Squarepusher; Building Steam With a Grain of Salt by DJ Shadow; Papua New Guinea (Hybrid full length mix) by The Future Sound of London; Archangel by Burial; Breathe by Télépopmusik
- **both**: LFO (Leeds Warehouse mix) by LFO; Roygbiv by Boards of Canada; Atlas by Battles; Everything You Do Is a Balloon by Boards of Canada; Archangel by Burial; I Wanna Be Your STD by Jimmy Edgar; I Love Acid by Luke Vibert; Eutow by Autechre; My Red Hot Car by Squarepusher; Eyen by Plaid feat. Benet Walsh

### Lose Yourself by Eminem

- **now**: Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Heathens by twenty one pilots; Gangsta’s Paradise by Coolio featuring L.V.; In da Club by 50 Cent; bad guy by Billie Eilish; Nothing Compares 2 U by Sinéad O’Connor; Hey Ya! by OutKast; My Band by D12; Remember the Name by Fort Minor feat. Styles of Beyond; All the Small Things by blink‐182
- **counted**: Fight Music by D12; Purple Pills by D12; In da Club by 50 Cent; Break Ya Neck by Busta Rhymes; Still D.R.E. by Dr. Dre; X Gon’ Give It to Ya by DMX; Forever by Drake, Kanye West, Lil Wayne & Eminem; Fast Lane by Bad Meets Evil; Drop It Like It’s Hot by Snoop Dogg; Numb / Encore by Jay‐Z / Linkin Park
- **swapped**: In da Club by 50 Cent; Fight Music by D12; Break Ya Neck by Busta Rhymes; X Gon’ Give It to Ya by DMX; Forever by Drake, Kanye West, Lil Wayne & Eminem; Wanksta by 50 Cent; Fast Lane by Bad Meets Evil; Drop It Like It’s Hot by Snoop Dogg; Numb / Encore by Jay‐Z / Linkin Park; Smack That by Akon
- **filled**: In da Club by 50 Cent; Still D.R.E. by Dr. Dre; Fight Music by D12; The Next Episode by Dr. Dre; Gangsta's Paradise by Coolio; X Gon’ Give It to Ya by DMX; Numb / Encore by Jay‐Z / Linkin Park; Forever by Drake, Kanye West, Lil Wayne & Eminem; Break Ya Neck by Busta Rhymes; Smack That by Akon
- **both**: In da Club by 50 Cent; Fast Lane by Bad Meets Evil; X Gon’ Give It to Ya by DMX; Stronger by Kanye West; Ms. Jackson by OutKast; Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Fight Music by D12; Heathens by twenty one pilots; Gangsta’s Paradise by Coolio featuring L.V.; Break Ya Neck by Busta Rhymes

### Juicy by The Notorious B.I.G.

- **now**: C.R.E.A.M. by Wu‐Tang Clan; It Was a Good Day by Ice Cube; Get Money by Junior M.A.F.I.A.; Regulate by Warren G; Shook Ones Pt. II by Mobb Deep; Ms. Fat Booty by Mos Def; I Got 5 on It by Luniz; Protect Ya Neck by Wu‐Tang Clan; No Diggity by Blackstreet; Survival of the Fittest by Mobb Deep
- **counted**: Get Money by Junior M.A.F.I.A.; Big Pimpin' by Jay‐Z; Check Yo Self by Ice Cube; Window Shopper by 50 Cent; Hard Knock Life (Ghetto Anthem) by Jay‐Z; Gin and Juice by Snoop Dogg; Hail Mary by 2Pac; Shook Ones, Pt. II by Mobb Deep; I Got 5 on It by Luniz; Regulate by Warren G
- **swapped**: Get Money by Junior M.A.F.I.A.; Big Pimpin' by Jay‐Z; Check Yo Self by Ice Cube; Window Shopper by 50 Cent; Real Muthaphuckkin’ G’s by Eazy‐E; Hard Knock Life (Ghetto Anthem) by Jay‐Z; Gin and Juice by Snoop Dogg; Hail Mary by 2Pac; Shook Ones, Pt. II by Mobb Deep; I Got 5 on It by Luniz
- **filled**: Get Money by Junior M.A.F.I.A.; Big Pimpin' by Jay‐Z; Shook Ones, Pt. II by Mobb Deep; It Was a Good Day by Ice Cube; Check Yo Self by Ice Cube; Regulate by Warren G; Gin and Juice by Snoop Dogg; Window Shopper by 50 Cent; I Got 5 on It by Luniz; Forgot About Dre by Dr. Dre
- **both**: Get Money by Junior M.A.F.I.A.; It Was a Good Day by Ice Cube; Shook Ones Pt. II by Mobb Deep; Regulate by Warren G; I Got 5 on It by Luniz; Real Muthaphuckkin’ G’s by Eazy‐E; Check Yo Self (remix) by Ice Cube; Ms. Fat Booty by Mos Def; Hip Hop Hooray by Naughty by Nature; Da Rockwilder by Method Man & Redman

### HUMBLE. by Kendrick Lamar

- **now**: XO TOUR Llif3 by Lil Uzi Vert; iSpy by KYLE feat. Lil Yachty; Mask Off by Future; Like by Future 3; Congratulations by Post Malone feat. Quavo; King’s Dead by Jay Rock feat. Future; Panda by Desiigner; Gucci Gang by Lil Pump; rockstar by Post Malone; Strip That Down by Liam Payne feat. Quavo
- **counted**: Like That by Future, Metro Boomin & Kendrick Lamar; Bank Account by 21 Savage; Mask Off by Future; T-Shirt by Migos; XO TOUR Llif3 by Lil Uzi Vert; Back on My BS by BigXthaPlug; The Box by Roddy Ricch; Plug Walk by Rich the Kid; Hot N*gga by Bobby Shmurda; MIDDLE CHILD by J. Cole
- **swapped**: Like That by Future, Metro Boomin & Kendrick Lamar; Bank Account by 21 Savage; Mask Off by Future; T-Shirt by Migos; XO TOUR Llif3 by Lil Uzi Vert; Bounce Back by Big Sean; Back on My BS by BigXthaPlug; The Box by Roddy Ricch; Plug Walk by Rich the Kid; Hot N*gga by Bobby Shmurda
- **filled**: Like That by Future, Metro Boomin & Kendrick Lamar; Mask Off by Future; XO TOUR Llif3 by Lil Uzi Vert; SICKO MODE by Travis Scott; Bank Account by 21 Savage; The Box by Roddy Ricch; No Role Modelz by J. Cole; God’s Plan by Drake; Ric Flair Drip by Offset & Metro Boomin; MIDDLE CHILD by J. Cole
- **both**: XO TOUR Llif3 by Lil Uzi Vert; Mask Off by Future; Bank Account by 21 Savage; Gucci Gang by Lil Pump; Ric Flair Drip by Offset & Metro Boomin; T-Shirt by Migos; The Box by Roddy Ricch; Panda by Desiigner; Magnolia by Playboi Carti; Look at Me! by XXXTENTACION

### Superstition by Stevie Wonder

- **now**: September by Earth, Wind & Fire; Spirit in the Sky by Norman Greenbaum; Play That Funky Music by Wild Cherry; Stuck in the Middle With You by Stealers Wheel; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; I Want You Back by The Jackson 5; Respect by Aretha Franklin; Green Onions by Booker T. & the MG’s; Love Train by The O’Jays; My Girl by The Temptations
- **counted**: It's Your Thing by The Isley Brothers; I’ll Take You There by The Staple Singers; My Guy by Mary Wells; Got to Give It Up (Part 1) by Marvin Gaye; You Can’t Hurry Love by The Supremes; Play That Funky Music by Wild Cherry; I Heard It Through the Grapevine by Marvin Gaye; Dancing in the Street by Martha Reeves & the Vandellas; Get Up Offa That Thing by James Brown; Papa Was a Rollin’ Stone by The Temptations
- **swapped**: It's Your Thing by The Isley Brothers; You Can’t Hurry Love by The Supremes; I’ll Take You There by The Staple Singers; My Guy by Mary Wells; Got to Give It Up (Part 1) by Marvin Gaye; Play That Funky Music by Wild Cherry; I Heard It Through the Grapevine by Marvin Gaye; Dancing in the Street by Martha Reeves & the Vandellas; Get Up Offa That Thing by James Brown; Papa Was a Rollin’ Stone by The Temptations
- **filled**: You Can’t Hurry Love by The Supremes; I Heard It Through the Grapevine by Marvin Gaye; Play That Funky Music by Wild Cherry; It's Your Thing by The Isley Brothers; I Want You Back by The Jackson 5; Got to Give It Up (Part 1) by Marvin Gaye; Respect by Aretha Franklin; I’ll Take You There by The Staple Singers; I Can’t Help Myself (Sugar Pie Honey Bunch) by The Four Tops; My Guy by Mary Wells
- **both**: Play That Funky Music by Wild Cherry; You Can’t Hurry Love by The Supremes; My Guy by Mary Wells; It’s Your Thing by The Isley Brothers; Respect by Aretha Franklin; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; I Heard It Through the Grapevine by Marvin Gaye; Easy by Commodores; Brick House by Commodores; Soul Man by Sam & Dave

### Respect by Aretha Franklin

- **now**: Soul Man by Sam & Dave; Sweet Soul Music by Arthur Conley; Walk Right In by The Rooftop Singers; Land of 1000 Dances by Wilson Pickett; (I Don't Know Why) But I Do by Clarence “Frogman” Henry; Green Onions by Booker T. & the MG’s; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; My Girl by The Temptations; Sugar, Sugar by The Archies; Stand by Me by Ben E. King
- **counted**: Land of 1000 Dances by Wilson Pickett; I Can't Help Myself (Sugar Pie, Honey Bunch) by The Four Tops; Soul Man by Sam & Dave; Stand by Me by Otis Redding; You Can’t Hurry Love by The Supremes; Dancing in the Street by Martha Reeves & the Vandellas; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; A Change Is Gonna Come by Sam Cooke; I Heard It Through the Grapevine by Marvin Gaye; This Old Heart of Mine (Is Weak for You) by The Isley Brothers
- **swapped**: I Can’t Help Myself (Sugar Pie Honey Bunch) by The Four Tops; Soul Man by Sam & Dave; Land of 1000 Dances by Wilson Pickett; You Can’t Hurry Love by The Supremes; Stand by Me by Otis Redding; A Change Is Gonna Come by Sam Cooke; Dancing in the Street by Martha Reeves & the Vandellas; Signed, Sealed, Delivered I’m Yours by Stevie Wonder; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; Everyday People by Sly & the Family Stone
- **filled**: I Can’t Help Myself (Sugar Pie Honey Bunch) by The Four Tops; You Can’t Hurry Love by The Supremes; Soul Man by Sam & Dave; Land of 1000 Dances by Wilson Pickett; A Change Is Gonna Come by Sam Cooke; Dancing in the Street by Martha Reeves & the Vandellas; Stand by Me by Otis Redding; Everyday People by Sly & the Family Stone; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; My Girl by The Temptations
- **both**: Soul Man by Sam & Dave; Land of 1000 Dances by Wilson Pickett; I Can’t Help Myself (Sugar Pie Honey Bunch) by The Four Tops; You Can’t Hurry Love by The Supremes; (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson; Rebel Rouser by Duane Eddy; My Girl by The Temptations; Everyday People by Sly & the Family Stone; Son of a Preacher Man by Dusty Springfield; This Will Be (an Everlasting Love) by Natalie Cole

### What's Going On by Marvin Gaye

- **now**: Smiling Faces Sometimes by The Undisputed Truth; What Becomes of the Broken Hearted by Jimmy Ruffin; Let’s Stay Together by Al Green; Respect by Aretha Franklin; War by Edwin Starr; Ain’t No Sunshine by Bill Withers; My Girl by The Temptations; A Change Is Gonna Come by Sam Cooke; Midnight Train to Georgia by Gladys Knight & the Pips; People Get Ready by The Impressions
- **counted**: It’s a Shame by The Spinners; Papa Was a Rollin’ Stone by The Temptations; A Change Is Gonna Come by Sam Cooke; Reach Out I'll Be There by The Four Tops; Tired of Being Alone by Al Green; My Cherie Amour by Stevie Wonder; Midnight Train to Georgia by Gladys Knight & the Pips; Never Can Say Goodbye by The Jackson 5; Just My Imagination (Running Away with Me) by The Temptations; My Guy by Mary Wells
- **swapped**: It’s a Shame by The Spinners; Smiling Faces Sometimes by The Undisputed Truth; Papa Was a Rollin’ Stone by The Temptations; A Change Is Gonna Come by Sam Cooke; Reach Out I'll Be There by The Four Tops; Tired of Being Alone by Al Green; My Cherie Amour by Stevie Wonder; Midnight Train to Georgia by Gladys Knight & the Pips; Never Can Say Goodbye by The Jackson 5; Just My Imagination (Running Away with Me) by The Temptations
- **filled**: It’s a Shame by The Spinners; Papa Was a Rollin’ Stone by The Temptations; A Change Is Gonna Come by Sam Cooke; Tired of Being Alone by Al Green; Reach Out I'll Be There by The Four Tops; Let’s Stay Together by Al Green; My Cherie Amour by Stevie Wonder; Smiling Faces Sometimes by The Undisputed Truth; Midnight Train to Georgia by Gladys Knight & the Pips; Just My Imagination (Running Away with Me) by The Temptations
- **both**: Smiling Faces Sometimes by The Undisputed Truth; A Change Is Gonna Come by Sam Cooke; Midnight Train to Georgia by Gladys Knight & the Pips; Let’s Stay Together by Al Green; War by Edwin Starr; Papa Was a Rollin’ Stone by The Temptations; Tired of Being Alone by Al Green; It’s a Shame by The Spinners; What Becomes of the Broken Hearted by Jimmy Ruffin; Respect by Aretha Franklin

### So What by Miles Davis

- **now**: ’Round Midnight by Miles Davis Quintet; Take Five by Dave Brubeck Quartet; Goodbye Pork Pie Hat by Charles Mingus; Moanin' by Art Blakey & The Jazz Messengers; Take Five by Dave Brubeck; Dedicated to You by Freddie Hubbard; Watermelon Man by Herbie Hancock; Django by Grant Green; Monk’s Dream by Thelonious Monk Trio; Stolen Moments by Oliver Nelson
- **counted**: Cantaloupe Island by Herbie Hancock; Better Git It in Your Soul by Charles Mingus; In a Sentimental Mood by Duke Ellington; Goodbye Pork Pie Hat by Charles Mingus; My Favorite Things by John Coltrane; There Will Never Be Another You by Lester Young; Autumn Leaves by Cannonball Adderley; Summertime by Charlie Parker; Watermelon Man by Herbie Hancock; Song for My Father by Horace Silver
- **swapped**: Goodbye Pork Pie Hat by Charles Mingus; Cantaloupe Island by Herbie Hancock; My Favorite Things by John Coltrane; Better Git It in Your Soul by Charles Mingus; In a Sentimental Mood by Duke Ellington; There Will Never Be Another You by Lester Young; Autumn Leaves by Cannonball Adderley; Summertime by Charlie Parker; Watermelon Man by Herbie Hancock; Song for My Father by Horace Silver
- **filled**: Goodbye Pork Pie Hat by Charles Mingus; My Favorite Things by John Coltrane; Cantaloupe Island by Herbie Hancock; In a Sentimental Mood by Duke Ellington; Better Git It in Your Soul by Charles Mingus; Watermelon Man by Herbie Hancock; Autumn Leaves by Cannonball Adderley; There Will Never Be Another You by Lester Young; Take Five by Dave Brubeck; Summertime by Charlie Parker
- **both**: Goodbye Pork Pie Hat by Charles Mingus; Cantaloupe Island by Herbie Hancock; Take Five by Dave Brubeck; Watermelon Man by Herbie Hancock; My Favorite Things by John Coltrane; Autumn Leaves by Cannonball Adderley; Midnight Blue by Kenny Burrell; When Sunny Gets Blue by McCoy Tyner; Strange Meadow Lark by The Dave Brubeck Quartet; Infant Eyes by Wayne Shorter

### Take Five by Dave Brubeck Quartet

- **now**: Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard; Our Love Is Here to Stay by Marcus Roberts; It Never Entered My Mind by Mulgrew Miller & Wingspan; They Didn’t Believe Me by Beegie Adair; My Romance by Gene Ammons; Goodbye Pork Pie Hat by Charles Mingus; I Got It Bad and That Ain’t Good by The Oscar Peterson Trio; Moanin' by Art Blakey & The Jazz Messengers; Tranquillity by Bobby Hutcherson; When It’s Sleepytime Down South by Wynton Marsalis
- **counted**: Autumn Leaves by Chet Baker; Coffee Cold by Galt MacDermot; Moanin by Art Blakey; Blue Rondo a la Turk by Dave Brubeck; Goodbye Pork Pie Hat by Charles Mingus; Cantaloupe Island by Herbie Hancock; In a Sentimental Mood by Duke Ellington; The Girl from Ipanema by Stan Getz; There Will Never Be Another You by Lester Young; Blue Moon by Billie Holiday
- **swapped**: Autumn Leaves by Chet Baker; Goodbye Pork Pie Hat by Charles Mingus; Coffee Cold by Galt MacDermot; Moanin by Art Blakey; Blue Rondo a la Turk by Dave Brubeck; Cantaloupe Island by Herbie Hancock; In a Sentimental Mood by Duke Ellington; The Girl from Ipanema by Stan Getz; So What by Miles Davis; There Will Never Be Another You by Lester Young
- **filled**: Moanin by Art Blakey; Goodbye Pork Pie Hat by Charles Mingus; In a Sentimental Mood by Duke Ellington; Coffee Cold by Galt MacDermot; So What by Miles Davis; Autumn Leaves by Chet Baker; Cantaloupe Island by Herbie Hancock; The Girl from Ipanema by Stan Getz; Blue Rondo a la Turk by Dave Brubeck; I'll be seeing you by Billie Holiday
- **both**: Goodbye Pork Pie Hat by Charles Mingus; So What by Miles Davis; Cantaloupe Island by Herbie Hancock; My Foolish Heart by Bill Evans Trio; Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard; Autumn Leaves by Chet Baker; Our Love Is Here to Stay by Marcus Roberts; Coffee Cold by Galt MacDermot; It Never Entered My Mind by Mulgrew Miller & Wingspan; Moanin by Art Blakey

### The Thrill Is Gone by B.B. King

- **now**: Going Down by Freddie King; Damn Right, I’ve Got the Blues by Buddy Guy; Dust My Broom by Elmore James; Spoonful by Howlin’ Wolf; Born Under a Bad Sign by Albert King; Boom Boom by John Lee Hooker; My Babe by Little Walter; Mannish Boy by Muddy Waters; Sweet Home Chicago by Robert Johnson; Tears in Heaven by Eric Clapton
- **counted**: Mannish Boy by Muddy Waters; Boom Boom by John Lee Hooker; Smokestack Lightnin’ by Howlin’ Wolf; Pride and Joy by Stevie Ray Vaughan and Double Trouble; Green Onions by Booker T. & the MG’s; Gimme Shelter (remastered 2019) by The Rolling Stones
- **swapped**: Mannish Boy by Muddy Waters; Boom Boom by John Lee Hooker; Smokestack Lightnin’ by Howlin’ Wolf; I'm In the Mood (Live) by John Lee Hooker; Pride and Joy by Stevie Ray Vaughan and Double Trouble; Cold Shot by Stevie Ray Vaughan & Double Trouble; When Love Comes to Town by U2; Cause We’ve Ended as Lovers by Jeff Beck; Red House by Jimi Hendrix; Black Magic Woman by Fleetwood Mac
- **filled**: Mannish Boy by Muddy Waters; Boom Boom by John Lee Hooker; Smokestack Lightnin’ by Howlin’ Wolf; Pride and Joy by Stevie Ray Vaughan and Double Trouble; I'm In the Mood (Live) by John Lee Hooker; When Love Comes to Town by U2; Red House by Jimi Hendrix; Cause We’ve Ended as Lovers by Jeff Beck; I’d Rather Go Blind by Etta James; Black Magic Woman by Fleetwood Mac
- **both**: Mannish Boy by Muddy Waters; Boom Boom by John Lee Hooker; Smokestack Lightnin’ by Howlin’ Wolf; I'm In the Mood (Live) by John Lee Hooker; Pride and Joy by Stevie Ray Vaughan and Double Trouble; Cold Shot by Stevie Ray Vaughan & Double Trouble; When Love Comes to Town by U2; Cause We’ve Ended as Lovers by Jeff Beck; Red House by Jimi Hendrix; Black Magic Woman by Fleetwood Mac

### Three Little Birds by Bob Marley & The Wailers

- **now**: Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Riptide by Vance Joy; Legalize It by Peter Tosh; Don’t Worry, Be Happy by Bobby McFerrin; Pass the Dutchie by Musical Youth; You Can Get It If You Really Want by Jimmy Cliff; Night Nurse by Gregory Isaacs; The Harder They Come by Jimmy Cliff; The International Herb by Culture
- **counted**: Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Red Red Wine by UB40; Don’t Worry, Be Happy by Bobby McFerrin; Welcome to Jamrock by Damian Marley; Baby I Love Your Way by Big Mountain; Bad Boys (Theme From “Cops”) by Inner Circle; Pass the Dutchie by Musical Youth; Upside Down by Jack Johnson; Boogie Wonderland by Earth, Wind & Fire
- **swapped**: Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Free by Donavon Frankenreiter feat. Jack Johnson; Chase The Devil by Max Romeo; Red Red Wine by UB40; Funky Kingston by Toots and the Maytals; Don’t Worry, Be Happy by Bobby McFerrin; Welcome to Jamrock by Damian Marley; Murder She Wrote (Original Mix) by Chaka Demus & Pliers; Baby I Love Your Way by Big Mountain
- **filled**: Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Red Red Wine by UB40; Don’t Worry, Be Happy by Bobby McFerrin; Free by Donavon Frankenreiter feat. Jack Johnson; Welcome to Jamrock by Damian Marley; Chase The Devil by Max Romeo; 54 46 Was My Number by Toots and The Maytals; Baby I Love Your Way by Big Mountain; Bad Boys (Theme From “Cops”) by Inner Circle
- **both**: Get Up, Stand Up by The Wailers; I Shot the Sheriff by The Wailers; Don’t Worry, Be Happy by Bobby McFerrin; Pass the Dutchie by Musical Youth; Red Red Wine by UB40; Sweat (A La La La La Long) by Inner Circle; Murder She Wrote by Chaka Demus & Pliers; Riptide by Vance Joy; Free by Donavon Frankenreiter feat. Jack Johnson; Legalize It by Peter Tosh

### Blowin' in the Wind by Bob Dylan

- **now**: For What It’s Worth by Buffalo Springfield; Be My Baby by The Ronettes; People Get Ready by The Impressions; The Sound of Silence by Simon & Garfunkel; A Change Is Gonna Come by Sam Cooke; Imagine by John Lennon; Johnny B. Goode by Chuck Berry; London Calling by The Clash; Sittin' On The Dock Of The Bay by Otis Redding; Fortunate Son by Creedence Clearwater Revival
- **counted**: Wild World by Yusuf; A Change Is Gonna Come by Sam Cooke; The Sound of Silence by Simon & Garfunkel; Heart of Gold by Neil Young; Yesterday by The Beatles; Walk on the Wild Side by Lou Reed; Mrs. Robinson by Simon & Garfunkel; Good Vibrations by The Beach Boys; My Sweet Lord by George Harrison; Wild Horses by The Rolling Stones
- **swapped**: Maybellene by Chuck Berry; The Sound of Silence by Simon & Garfunkel; Wild World by Yusuf; Heart of Gold by Neil Young; A Change Is Gonna Come by Sam Cooke; Leaving on a Jet Plane by John Denver; Suzanne by Leonard Cohen; Yesterday by The Beatles; Louie Louie by The Kingsmen; Walk on the Wild Side by Lou Reed
- **filled**: The Sound of Silence by Simon & Garfunkel; Wild World by Yusuf; Heart of Gold by Neil Young; Maybellene by Chuck Berry; A Change Is Gonna Come by Sam Cooke; Leaving on a Jet Plane by John Denver; Yesterday by The Beatles; Walk on the Wild Side by Lou Reed; Suzanne by Leonard Cohen; Mrs. Robinson by Simon & Garfunkel
- **both**: A Change Is Gonna Come by Sam Cooke; The Sound of Silence by Simon & Garfunkel; Maybellene by Chuck Berry; Heart of Gold by Neil Young; For What It’s Worth by Buffalo Springfield; Suzanne by Leonard Cohen; Mrs. Robinson by Simon & Garfunkel; Johnny B. Goode by Chuck Berry; My Sweet Lord by George Harrison; Hound Dog by Elvis Presley

### Fast Car by Tracy Chapman

- **now**: Nothing Compares 2 U by Sinéad O’Connor; Let Her Go by Passenger; Free Fallin’ by Tom Petty; Don’t Dream It’s Over by Crowded House; Down Under by Men at Work; I’m Gonna Be (500 Miles) by The Proclaimers; Save Tonight by Eagle‐Eye Cherry; Stand by Me by Ben E. King; Take On Me by a‐ha; Time After Time by Cyndi Lauper
- **counted**: Wild World by Yusuf; I Try by Macy Gray; Free Fallin’ by Tom Petty; I’m on Fire by Bruce Springsteen; Into the Mystic by Van Morrison; The Boys of Summer by Don Henley; Don’t Know Why by Norah Jones; Landslide by Fleetwood Mac; Your Song by Elton John; Brown Eyed Girl by Van Morrison
- **swapped**: Heartbreak Warfare by John Mayer; Big Yellow Taxi by Counting Crows; Wild World by Yusuf; You Gotta Be by Des’ree; I Try by Macy Gray; Free Fallin’ by Tom Petty; Babylon by David Gray; I’m on Fire by Bruce Springsteen; Keep Your Head Up by Ben Howard; Weather With You by Crowded House
- **filled**: Free Fallin’ by Tom Petty; Wild World by Yusuf; Don’t Know Why by Norah Jones; I’m on Fire by Bruce Springsteen; Landslide by Fleetwood Mac; I Try by Macy Gray; Big Yellow Taxi by Counting Crows; The Boys of Summer by Don Henley; Your Song by Elton John; You Gotta Be by Des’ree
- **both**: Free Fallin’ by Tom Petty; I Try by Macy Gray; Landslide by Fleetwood Mac; Nothing Compares 2 U by Sinéad O’Connor; Heartbreak Warfare by John Mayer; Let Her Go by Passenger; Big Yellow Taxi by Counting Crows; Wild World by Yusuf; Don’t Dream It’s Over by Crowded House; You Gotta Be by Des’ree

### Chan Chan by Buena Vista Social Club

- **now**: La camisa negra by Juanes; Mandinga by Rubén González; Amor verdadero by Afro-Cuban All Stars; Tuyo by Rodrigo Amarante; Rain Over Me by Pitbull featuring Marc Anthony; La vida es un carnaval by Celia Cruz; ¿Dónde estabas tú? by Omara Portuondo; Labios compartidos by Maná; Bamboleo by Gipsy Kings; Oye como va by Tito Puente
- **counted**: 
- **swapped**: Bamboleo by Gipsy Kings; La camisa negra by Juanes; Clandestino by Manu Chao; Rain Over Me by Pitbull featuring Marc Anthony; Mas Que Nada by Sérgio Mendes; La vida es un carnaval by Celia Cruz; (Sittin’ on) The Dock of the Bay by Otis Redding; Labios compartidos by Maná; Do It Again by Steely Dan; Oye como va by Tito Puente
- **filled**: La camisa negra by Juanes; Mandinga by Rubén González; Amor verdadero by Afro-Cuban All Stars; Tuyo by Rodrigo Amarante; Rain Over Me by Pitbull featuring Marc Anthony; La vida es un carnaval by Celia Cruz; ¿Dónde estabas tú? by Omara Portuondo; Labios compartidos by Maná; Bamboleo by Gipsy Kings; Oye como va by Tito Puente
- **both**: Bamboleo by Gipsy Kings; Clandestino by Manu Chao; La camisa negra by Juanes; Ain’t No Sunshine by Bill Withers; Mandinga by Rubén González; Amor verdadero by Afro-Cuban All Stars; Tuyo by Rodrigo Amarante; Rain Over Me by Pitbull featuring Marc Anthony; La vida es un carnaval by Celia Cruz; Mas Que Nada by Sérgio Mendes

### cardigan by Taylor Swift

- **now**: Heather by Conan Gray; ceilings by Lizzy McAlpine; deja vu by Olivia Rodrigo; Levitating by Dua Lipa; drivers license by Olivia Rodrigo; Until I Found You by Stephen Sanchez; Watermelon Sugar by Harry Styles; Break My Heart by Dua Lipa; we fell in love in october by girl in red; Kyoto by Phoebe Bridgers
- **counted**: Chemtrails Over the Country Club by Lana Del Rey; Lose You to Love Me by Selena Gomez; Liability by Lorde; Midnight Sky by Miley Cyrus; Perfect Places by Lorde; Matilda by Harry Styles; TV by Billie Eilish; Happiness is a butterfly by Lana Del Rey; Heather by Conan Gray; ceilings by Lizzy McAlpine
- **swapped**: Remember That Night? by Sara Kays; Daisies by Katy Perry; Reckless by Madison Beer; Afterglow by Ed Sheeran; Chemtrails Over the Country Club by Lana Del Rey; The Steps by HAIM; Lose You to Love Me by Selena Gomez; Astronomy by Conan Gray; IDK You Yet by Alexander 23; Liability by Lorde
- **filled**: Chemtrails Over the Country Club by Lana Del Rey; Liability by Lorde; Lose You to Love Me by Selena Gomez; Remember That Night? by Sara Kays; Daisies by Katy Perry; Perfect Places by Lorde; Reckless by Madison Beer; Heather by Conan Gray; Midnight Sky by Miley Cyrus; Astronomy by Conan Gray
- **both**: ceilings by Lizzy McAlpine; Liability by Lorde; Heather by Conan Gray; Remember That Night? by Sara Kays; Daisies by Katy Perry; deja vu by Olivia Rodrigo; Reckless by Madison Beer; Levitating by Dua Lipa; drivers license by Olivia Rodrigo; Afterglow by Ed Sheeran

### TEXAS HOLD 'EM by Beyoncé

- **now**: Scared to Start by Michael Marcagi; Hurt by Johnny Cash; Beautiful Things by Benson Boone; On the Road Again by Willie Nelson; La noia by Angelina Mango; Jolene by Dolly Parton; Home by Good Neighbours; You’re Still the One by Shania Twain; Lose Control by Teddy Swims; Take Me Home, Country Roads by John Denver
- **counted**: Scared to Start by Michael Marcagi; Austin (Boots Stop Workin’) by Dasha; yes, and? by Ariana Grande; Lovin on Me by Jack Harlow; Slow It Down by Benson Boone; Lose Control by Teddy Swims; Belong Together by Mark Ambor; we can’t be friends (wait for your love) by Ariana Grande; Saturn by SZA; Illusion (The Blaze remix) by Dua Lipa
- **swapped**: Scared to Start by Michael Marcagi; Hurt by Johnny Cash; Austin (Boots Stop Workin’) by Dasha; On the Road Again by Willie Nelson; yes, and? by Ariana Grande; Jolene by Dolly Parton; Lovin on Me by Jack Harlow; You’re Still the One by Shania Twain; Tell Ur Girlfriend by Lay Bankz; Take Me Home, Country Roads by John Denver
- **filled**: Scared to Start by Michael Marcagi; Hurt by Johnny Cash; yes, and? by Ariana Grande; On the Road Again by Willie Nelson; Austin (Boots Stop Workin’) by Dasha; Jolene by Dolly Parton; Lovin on Me by Jack Harlow; You’re Still the One by Shania Twain; Lose Control by Teddy Swims; Take Me Home, Country Roads by John Denver
- **both**: Scared to Start by Michael Marcagi; Austin by Dasha; Lose Control by Teddy Swims; Beautiful Things by Benson Boone; Belong Together by Mark Ambor; yes, and? by Ariana Grande; Home by Good Neighbours; Water by Tyla; Stick Season by Noah Kahan; Lovin on Me by Jack Harlow

### BREAK MY SOUL by Beyoncé

- **now**: About Damn Time by Lizzo; Sunroof by Nicky Youre & dazy; Afraid to Feel by LF SYSTEM; APESHIT by THE CARTERS; As It Was by Harry Styles; Surprise by Chlöe; 2 Be Loved (Am I Ready) by Lizzo; Hold the Girl by Rina Sawayama; DESPECHÁ by ROSALÍA; Treat Me by Chlöe
- **counted**: About Damn Time by Lizzo; Super Freaky Girl by Nicki Minaj; Massive by Drake; Hold Me Closer by Elton John & Britney Spears; DESPECHÁ by ROSALÍA; Good Ones by Charli XCX; Rush by Troye Sivan; Born This Way by Lady Gaga; Anti‐Hero by Taylor Swift; Woman by Doja Cat
- **swapped**: Last Last by Burna Boy; About Damn Time by Lizzo; Free Yourself by Jessie Ware; Super Freaky Girl by Nicki Minaj; Massive by Drake; Her by Megan Thee Stallion; Hold Me Closer by Elton John & Britney Spears; 2 Be Loved (Am I Ready) by Lizzo; Numb by Marshmello & Khalid; DESPECHÁ by ROSALÍA
- **filled**: About Damn Time by Lizzo; Super Freaky Girl by Nicki Minaj; Last Last by Burna Boy; Free Yourself by Jessie Ware; Massive by Drake; Hold Me Closer by Elton John & Britney Spears; Her by Megan Thee Stallion; DESPECHÁ by ROSALÍA; 2 Be Loved (Am I Ready) by Lizzo; Numb by Marshmello & Khalid
- **both**: About Damn Time by Lizzo; 2 Be Loved (Am I Ready) by Lizzo; DESPECHÁ by ROSALÍA; Afraid to Feel by LF SYSTEM; Last Last by Burna Boy; Her by Megan Thee Stallion; Betty (Get Money) by Yung Gravy; 2 Die 4 by Tove Lo; No One Dies From Love by Tove Lo; Sunroof by Nicky Youre & dazy

### Everything in Its Right Place by Radiohead

- **now**: Where Is My Mind? by Pixies; In the Aeroplane Over the Sea by Neutral Milk Hotel; Harder, Better, Faster, Stronger by Daft Punk; Enjoy the Silence by Depeche Mode; Black Swan by Thom Yorke; Porcelain by Moby; Only Shallow by My Bloody Valentine; Invaders Must Die by The Prodigy; When You Sleep by My Bloody Valentine; Jóga by Björk
- **counted**: Suspirium by Thom Yorke; Hearing Damage by Thom Yorke; Fake Empire by The National; Obstacle 1 by Interpol; This Mess We’re In by PJ Harvey; Two Weeks by Grizzly Bear; Neighborhood #1 (Tunnels) by Arcade Fire; Paradise Circus (Gui Boratto remix) by Massive Attack; My Girls by Animal Collective; Sugar for the Pill by Slowdive
- **swapped**: Suspirium by Thom Yorke; Harder, Better, Faster, Stronger by Daft Punk; Hearing Damage by Thom Yorke; Enjoy the Silence by Depeche Mode; Out of Time by Blur; Porcelain by Moby; Fake Empire by The National; Invaders Must Die by The Prodigy; Free in the Knowledge by The Smile; Jóga by Björk
- **filled**: Suspirium by Thom Yorke; Harder, Better, Faster, Stronger by Daft Punk; Hearing Damage by Thom Yorke; Enjoy the Silence by Depeche Mode; Obstacle 1 by Interpol; Porcelain by Moby; Out of Time by Blur; Invaders Must Die by The Prodigy; Fake Empire by The National; Jóga by Björk
- **both**: Obstacle 1 by Interpol; Two Weeks by Grizzly Bear; Svefn‐g‐englar by Sigur Rós; Where Is My Mind? by Pixies; In the Aeroplane Over the Sea by Neutral Milk Hotel; Harder, Better, Faster, Stronger by Daft Punk; Suspirium by Thom Yorke; Enjoy the Silence by Depeche Mode; Hearing Damage by Thom Yorke; Porcelain by Moby

### Heartless by Kanye West

- **now**: Reborn by KIDS SEE GHOSTS; Harder, Better, Faster, Stronger by Daft Punk; 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima; Enjoy the Silence by Depeche Mode; Porcelain by Moby; Invaders Must Die by The Prodigy; Jóga by Björk; Hey Boy Hey Girl by The Chemical Brothers; Born Slippy by Underworld; family ties by Baby Keem & Kendrick Lamar
- **counted**: Lollipop by Lil Wayne; Forever by Drake, Kanye West, Lil Wayne & Eminem; ORANGE SODA by Baby Keem; MY EYES by Travis Scott; Reborn by KIDS SEE GHOSTS; 4th Dimension by KIDS SEE GHOSTS; Work Out by J Cole; BUTTERFLY EFFECT by Travis Scott; Day ’n’ Nite (Nightmare) by Kid Cudi; The Way Life Goes by Lil Uzi Vert feat. Oh Wonder
- **swapped**: Simple As… by Kid Cudi; Harder, Better, Faster, Stronger by Daft Punk; Lollipop by Lil Wayne; Enjoy the Silence by Depeche Mode; Forever by Drake, Kanye West, Lil Wayne & Eminem; Porcelain by Moby; Empty Out Your Pockets by Juice WRLD; Invaders Must Die by The Prodigy; ORANGE SODA by Baby Keem; Jóga by Björk
- **filled**: Lollipop by Lil Wayne; Harder, Better, Faster, Stronger by Daft Punk; Forever by Drake, Kanye West, Lil Wayne & Eminem; Enjoy the Silence by Depeche Mode; HUMBLE. by Kendrick Lamar; Porcelain by Moby; MY EYES by Travis Scott; Invaders Must Die by The Prodigy; ORANGE SODA by Baby Keem; Jóga by Björk
- **both**: Reborn by KIDS SEE GHOSTS; BUTTERFLY EFFECT by Travis Scott; HUMBLE. by Kendrick Lamar; 3005 by Childish Gambino; Harder, Better, Faster, Stronger by Daft Punk; Simple As… by Kid Cudi; 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima; Enjoy the Silence by Depeche Mode; Lollipop by Lil Wayne; Porcelain by Moby

### Old Town Road by Lil Nas X

- **now**: bad guy by Billie Eilish; Don't by eAeon feat. RM; Hurt by Johnny Cash; On the Road Again by Willie Nelson; Someone You Loved by Lewis Capaldi; Jolene by Dolly Parton; Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee; Lalala by Y2K & bbno$; You’re Still the One by Shania Twain; Don’t Call Me Up by Mabel
- **counted**: OUTRO. by BTS; Skit : R U Happy Now? by BTS; Talk by Khalid; Truth Hurts by Lizzo; Sucker by Jonas Brothers; If I Can’t Have You by Shawn Mendes; Higher Love by Kygo & Whitney Houston; Never Really Over by Katy Perry; Rescue Me by OneRepublic; Con calma by Daddy Yankee
- **swapped**: OUTRO. by BTS; Hurt by Johnny Cash; Skit : R U Happy Now? by BTS; On the Road Again by Willie Nelson; The Git Up by Blanco Brown; Jolene by Dolly Parton; Talk by Khalid; You’re Still the One by Shania Twain; Truth Hurts by Lizzo; Take Me Home, Country Roads by John Denver
- **filled**: OUTRO. by BTS; Hurt by Johnny Cash; Skit : R U Happy Now? by BTS; On the Road Again by Willie Nelson; Talk by Khalid; Jolene by Dolly Parton; bad guy by Billie Eilish; Sucker by Jonas Brothers; You’re Still the One by Shania Twain; The Git Up by Blanco Brown
- **both**: Truth Hurts by Lizzo; Señorita by Shawn Mendes & Camila Cabello; If I Can’t Have You by Shawn Mendes; ROXANNE by Arizona Zervas; bad guy by Billie Eilish; Don't by eAeon feat. RM; Hurt by Johnny Cash; OUTRO. by BTS; On the Road Again by Willie Nelson; Skit : R U Happy Now? by BTS

### I Had Some Help by Post Malone

- **now**: A Bar Song (Tipsy) by Shaboozey; Hurt by Johnny Cash; Austin (Boots Stop Workin’) by Dasha; On the Road Again by Willie Nelson; Stargazing by Myles Smith; Jolene by Dolly Parton; Belong Together by Mark Ambor; You’re Still the One by Shania Twain; Beautiful Things by Benson Boone; Take Me Home, Country Roads by John Denver
- **counted**: Lies Lies Lies by Morgan Wallen; Love Somebody by Morgan Wallen; A Bar Song (Tipsy) by Shaboozey; Ain't No Love in Oklahoma (from "Twisters: The Album") by Luke Combs; Austin (Boots Stop Workin’) by Dasha; Scared to Start by Michael Marcagi; When It Rains It Pours by Luke Combs; Pink Skies by Zach Bryan; Slow It Down by Benson Boone; Stargazing by Myles Smith
- **swapped**: Lies Lies Lies by Morgan Wallen; Hurt by Johnny Cash; Love Somebody by Morgan Wallen; On the Road Again by Willie Nelson; A Bar Song (Tipsy) by Shaboozey; Jolene by Dolly Parton; Ain't No Love in Oklahoma (from "Twisters: The Album") by Luke Combs; You’re Still the One by Shania Twain; Austin (Boots Stop Workin’) by Dasha; Take Me Home, Country Roads by John Denver
- **filled**: Lies Lies Lies by Morgan Wallen; Hurt by Johnny Cash; A Bar Song (Tipsy) by Shaboozey; On the Road Again by Willie Nelson; Love Somebody by Morgan Wallen; Jolene by Dolly Parton; Austin (Boots Stop Workin’) by Dasha; You’re Still the One by Shania Twain; Ain't No Love in Oklahoma (from "Twisters: The Album") by Luke Combs; Take Me Home, Country Roads by John Denver
- **both**: A Bar Song (Tipsy) by Shaboozey; Austin (Boots Stop Workin’) by Dasha; Scared to Start by Michael Marcagi; Stargazing by Myles Smith; Belong Together by Mark Ambor; Ain’t No Love in Oklahoma by Luke Combs; Slow It Down by Benson Boone; MILLION DOLLAR BABY by Tommy Richman; Pink Skies by Zach Bryan; Please Please Please by Sabrina Carpenter

### Get Lucky by Daft Punk

- **now**: Royals by Lorde; Dancing Queen by ABBA; Riptide by Vance Joy; Stayin’ Alive by Bee Gees; Safe and Sound by Capital Cities; Daddy Cool by Boney M.; Rather Be by Clean Bandit feat. Jess Glynne; Hot Stuff by Donna Summer; Rude by MAGIC!; Upside Down by Diana Ross
- **counted**: Happy (From Despicable Me 2) by Pharrell Williams; Falling by HAIM; I Feel It Coming by The Weeknd; Treasure by Bruno Mars; CAN’T STOP THE FEELING! by Justin Timberlake; Entertainment by Phoenix; Overnight by Parcels; Safe and Sound by Capital Cities; Civilization by Justice; We Can’t Stop by Miley Cyrus
- **swapped**: Happy (From Despicable Me 2) by Pharrell Williams; Dancing Queen by ABBA; Falling by HAIM; Stayin’ Alive by Bee Gees; I Feel It Coming by The Weeknd; Daddy Cool by Boney M.; Sofía by Álvaro Soler; Hot Stuff by Donna Summer; Music Takes You Back by Modjo; Upside Down by Diana Ross
- **filled**: Happy (From Despicable Me 2) by Pharrell Williams; Dancing Queen by ABBA; I Feel It Coming by The Weeknd; Stayin’ Alive by Bee Gees; Safe and Sound by Capital Cities; Daddy Cool by Boney M.; Treasure by Bruno Mars; Hot Stuff by Donna Summer; CAN’T STOP THE FEELING! by Justin Timberlake; Upside Down by Diana Ross
- **both**: Safe and Sound by Capital Cities; Royals by Lorde; Wake Me Up by Avicii; Love Me Again by John Newman; Dancing Queen by ABBA; Happy (From Despicable Me 2) by Pharrell Williams; Riptide by Vance Joy; Stayin’ Alive by Bee Gees; Falling by HAIM; Daddy Cool by Boney M.

### Love on the Brain by Rihanna

- **now**: Starving by Hailee Steinfeld & Grey feat. Zedd; Superstition by Stevie Wonder; Work From Home by Fifth Harmony feat. Ty Dolla $ign; What’s Going On by Marvin Gaye; Issues by Julia Michaels; Feeling Good by Nina Simone; PILLOWTALK by ZAYN; Respect by Aretha Franklin; Scars to Your Beautiful by Alessia Cara; Hit the Road Jack by Ray Charles
- **counted**: PILLOWTALK by ZAYN; Fallin’ by Alicia Keys; It Will Rain by Bruno Mars; Location by Khalid; Shallow by Lady Gaga; Never Be the Same by Camila Cabello; If I Ain’t Got You by Alicia Keys; Love The Way You Lie by Eminem; I’m Not the Only One by Sam Smith; no tears left to cry by Ariana Grande
- **swapped**: PILLOWTALK by ZAYN; Superstition by Stevie Wonder; Chun‐Li by Nicki Minaj; What’s Going On by Marvin Gaye; Praying by Kesha; Feeling Good by Nina Simone; Fallin’ by Alicia Keys; Respect by Aretha Franklin; Sativa by Jhené Aiko; Hit the Road Jack by Ray Charles
- **filled**: PILLOWTALK by ZAYN; Superstition by Stevie Wonder; Fallin’ by Alicia Keys; What’s Going On by Marvin Gaye; Love The Way You Lie by Eminem; Feeling Good by Nina Simone; Issues by Julia Michaels; Respect by Aretha Franklin; Shallow by Lady Gaga; Hit the Road Jack by Ray Charles
- **both**: PILLOWTALK by ZAYN; Issues by Julia Michaels; Location by Khalid; no tears left to cry by Ariana Grande; Starving by Hailee Steinfeld & Grey feat. Zedd; Superstition by Stevie Wonder; Work From Home by Fifth Harmony feat. Ty Dolla $ign; What’s Going On by Marvin Gaye; Chun‐Li by Nicki Minaj; Feeling Good by Nina Simone

### Shallow by Lady Gaga

- **now**: Black Eyes by Bradley Cooper; Jockey Full of Bourbon by Tom Waits; Maybe It’s Time by Bradley Cooper; Suzanne by Leonard Cohen; You Can Call Me Al by Paul Simon; A Case of You by Joni Mitchell; Hurdy Gurdy Man by Donovan; Luka by Suzanne Vega; Diamonds & Rust by Joan Baez; A New England by Billy Bragg
- **counted**: Let You Love Me by Rita Ora; Be Alright by Dean Lewis; Never Really Over by Katy Perry; Someone You Loved by Lewis Capaldi; If I Can’t Have You by Shawn Mendes; Dancing With a Stranger by Sam Smith; All of Me by John Legend; Stay With Me by Sam Smith; Say Something by A Great Big World; Sweet but Psycho by Ava Max
- **swapped**: Let You Love Me by Rita Ora; Jockey Full of Bourbon by Tom Waits; Love Someone by Lukas Graham; Suzanne by Leonard Cohen; Be Alright by Dean Lewis; You Can Call Me Al by Paul Simon; Lost Without You by Freya Ridings; A Case of You by Joni Mitchell; Control by Zoe Wees; Hurdy Gurdy Man by Donovan
- **filled**: Let You Love Me by Rita Ora; Jockey Full of Bourbon by Tom Waits; Someone You Loved by Lewis Capaldi; Suzanne by Leonard Cohen; Be Alright by Dean Lewis; You Can Call Me Al by Paul Simon; Love Someone by Lukas Graham; A Case of You by Joni Mitchell; All of Me by John Legend; Hurdy Gurdy Man by Donovan
- **both**: Black Eyes by Bradley Cooper; Jockey Full of Bourbon by Tom Waits; Let You Love Me by Rita Ora; Maybe It’s Time by Bradley Cooper; Suzanne by Leonard Cohen; Love Someone by Lukas Graham; You Can Call Me Al by Paul Simon; Be Alright by Dean Lewis; A Case of You by Joni Mitchell; Lost Without You by Freya Ridings

### Another One Bites the Dust by Queen

- **now**: Eye of the Tiger by Survivor; Take On Me by a‐ha; Don’t Stop Believin’ by Journey; Down Under by Men at Work; Jump by Van Halen; Tainted Love by Soft Cell; Your Love by The Outfield; Africa by Toto; I Love Rock ’n’ Roll by Joan Jett & the Blackhearts; Livin’ on a Prayer by Bon Jovi
- **counted**: Living on My Own by Freddie Mercury; I Love Rock 'n' Roll by Joan Jett and the Blackhearts; Sweet Home Alabama by Lynyrd Skynyrd; Eye of the Tiger by Survivor; Sweet Dreams (Are Made of This) by Eurythmics; Livin’ on a Prayer by Bon Jovi; Should I Stay or Should I Go by The Clash; Pour Some Sugar on Me by Def Leppard; Highway to Hell by AC/DC; You Shook Me All Night Long by AC/DC
- **swapped**: The Great Pretender by Freddie Mercury; Living on My Own by Freddie Mercury; I Love Rock 'n' Roll by Joan Jett and the Blackhearts; Exagerado by Cazuza; Sweet Home Alabama by Lynyrd Skynyrd; Eye of the Tiger by Survivor; Sweet Dreams (Are Made of This) by Eurythmics; Livin’ on a Prayer by Bon Jovi; Should I Stay or Should I Go by The Clash; Pour Some Sugar on Me by Def Leppard
- **filled**: Sweet Dreams (Are Made of This) by Eurythmics; Eye of the Tiger by Survivor; Livin’ on a Prayer by Bon Jovi; Sweet Home Alabama by Lynyrd Skynyrd; Take On Me by a‐ha; Sweet Child o’ Mine by Guns N’ Roses; Should I Stay or Should I Go by The Clash; Highway to Hell by AC/DC; I Love Rock 'n' Roll by Joan Jett and the Blackhearts; Welcome to the Jungle by Guns N’ Roses
- **both**: Eye of the Tiger by Survivor; Take On Me by a‐ha; Livin’ on a Prayer by Bon Jovi; Sweet Home Alabama by Lynyrd Skynyrd; Don’t Stop Believin’ by Journey; Should I Stay or Should I Go by The Clash; Down Under by Men at Work; Sweet Child o’ Mine by Guns N’ Roses; Africa by Toto; You Give Love a Bad Name by Bon Jovi

### Heart of Glass by Blondie

- **now**: Echo Beach by Martha and the Muffins; Video Killed the Radio Star by The Buggles; E=mc² by Big Audio Dynamite; My Sharona by The Knack; Love Shack by The B‐52s; Cherry Bomb by The Runaways; Don’t You Want Me by The Human League; Walk Like an Egyptian by The Bangles; We Got the Beat by The Go‐Go’s; Making Plans for Nigel by XTC
- **counted**: Echo Beach by Martha and the Muffins; Rise by Public Image Ltd.; We Got the Beat by The Go‐Go’s; Yes Sir, I Can Boogie by Baccara; Town Called Malice by The Jam; You Make Me Feel (Mighty Real) by Sylvester; 99 Red Balloons (club mix) by Nena; Whip It by DEVO; Eighties by Killing Joke; Don’t You Want Me by The Human League
- **swapped**: Echo Beach by Martha and the Muffins; E=mc² by Big Audio Dynamite; Rise by Public Image Ltd.; We Got the Beat by The Go‐Go’s; Yes Sir, I Can Boogie by Baccara; Town Called Malice by The Jam; On the Radio by Donna Summer; You Make Me Feel (Mighty Real) by Sylvester; 99 Red Balloons (club mix) by Nena; Whip It by DEVO
- **filled**: Echo Beach by Martha and the Muffins; E=mc² by Big Audio Dynamite; Rise by Public Image Ltd.; Don’t You Want Me by The Human League; Town Called Malice by The Jam; Whip It by DEVO; Psycho Killer by Talking Heads; We Got the Beat by The Go‐Go’s; Video Killed the Radio Star by The Buggles; This Must Be the Place (Naive Melody) [2005 remaster] by Talking Heads
- **both**: Echo Beach by Martha and the Muffins; E=mc² by Big Audio Dynamite; We Got the Beat by The Go‐Go’s; Video Killed the Radio Star by The Buggles; Don’t You Want Me by The Human League; My Sharona by The Knack; Town Called Malice by The Jam; Rise by Public Image Ltd.; Eighties by Killing Joke; Making Plans for Nigel by XTC

### Miss You by The Rolling Stones

- **now**: Stuck in the Middle With You by Stealers Wheel; More Than a Feeling by Boston; Long Train Runnin’ by The Doobie Brothers; Sunshine of Your Love by Cream; The Boys Are Back in Town by Thin Lizzy; A Horse With No Name by America; My Sweet Lord by George Harrison; Dreams by Fleetwood Mac; Sultans of Swing by Dire Straits; La Grange by ZZ Top
- **counted**: Once Upon a Time in the West by Dire Straits; Six Blade Knife by Dire Straits; Band on the Run (2010 remaster) by Paul McCartney & Wings; Long Cool Woman (in a Black Dress) by The Hollies; Midnight Rider by The Allman Brothers Band; Do It Again by Steely Dan; Cocaine by Eric Clapton; Ventura Highway by America; Walking on the Moon by The Police; Dirty Work by Steely Dan
- **swapped**: Hypnotized by Fleetwood Mac; Once Upon a Time in the West by Dire Straits; Six Blade Knife by Dire Straits; Band on the Run (2010 remaster) by Paul McCartney & Wings; Long Cool Woman (in a Black Dress) by The Hollies; Midnight Rider by The Allman Brothers Band; Do It Again by Steely Dan; Cocaine by Eric Clapton; Ventura Highway by America; Jealous Guy by John Lennon
- **filled**: Once Upon a Time in the West by Dire Straits; Down to the Waterline by Dire Straits; Do It Again by Steely Dan; Long Cool Woman (in a Black Dress) by The Hollies; Band on the Run (2010 remaster) by Paul McCartney & Wings; Cocaine by Eric Clapton; Ventura Highway by America; Hypnotized by Fleetwood Mac; Dirty Work by Steely Dan; Stuck in the Middle With You by Stealers Wheel
- **both**: Long Train Runnin’ by The Doobie Brothers; Stuck in the Middle With You by Stealers Wheel; My Sweet Lord by George Harrison; Hypnotized by Fleetwood Mac; More Than a Feeling by Boston; Once Upon a Time in the West by Dire Straits; Six Blade Knife by Dire Straits; Sunshine of Your Love by Cream; The Boys Are Back in Town by Thin Lizzy; Band on the Run (2010 remaster) by Paul McCartney & Wings

### I Was Made for Lovin' You by KISS

- **now**: Black Betty by Ram Jam; Poison by Alice Cooper; Eye of the Tiger by Survivor; Jump by Van Halen; We’re Not Gonna Take It by Twisted Sister; The Final Countdown by Europe; Hold the Line by Toto; More Than a Feeling by Boston; Your Love by The Outfield; I Love Rock ’n’ Roll by Joan Jett & the Blackhearts
- **counted**: Girls, Girls, Girls by Mötley Crüe; We’re Not Gonna Take It by Twisted Sister; You Give Love a Bad Name by Bon Jovi; Rock You Like a Hurricane by Scorpions; Back in Black by AC/DC; Livin’ on a Prayer by Bon Jovi; Hold the Line by Toto; Sweet Child o’ Mine by Guns N’ Roses; I’m Still Standing by Elton John; I Wanna Rock by Twisted Sister
- **swapped**: Girls, Girls, Girls by Mötley Crüe; Back in Black by AC/DC; We’re Not Gonna Take It by Twisted Sister; You Give Love a Bad Name by Bon Jovi; Sweet Child o’ Mine by Guns N’ Roses; Rock You Like a Hurricane by Scorpions; Livin’ on a Prayer by Bon Jovi; Hold the Line by Toto; I’m Still Standing by Elton John; I Wanna Rock by Twisted Sister
- **filled**: Sweet Child o’ Mine by Guns N’ Roses; Back in Black by AC/DC; Livin’ on a Prayer by Bon Jovi; You Give Love a Bad Name by Bon Jovi; I’m Still Standing by Elton John; Hold the Line by Toto; Highway to Hell by AC/DC; Eye of the Tiger by Survivor; Rock You Like a Hurricane by Scorpions; We’re Not Gonna Take It by Twisted Sister
- **both**: We’re Not Gonna Take It by Twisted Sister; Hold the Line by Toto; Eye of the Tiger by Survivor; Black Betty by Ram Jam; Livin’ on a Prayer by Bon Jovi; Poison by Alice Cooper; I Wanna Rock by Twisted Sister; You Give Love a Bad Name by Bon Jovi; Rock You Like a Hurricane by Scorpions; Highway to Hell by AC/DC

### Where Did You Sleep Last Night by Nirvana

- **now**: Black Hole Sun by Soundgarden; Black by Pearl Jam; Would? by Alice in Chains; Californication by Red Hot Chili Peppers; 1979 by The Smashing Pumpkins; Everlong by Foo Fighters; Boulevard of Broken Dreams by Green Day; Karma Police by Radiohead; Nothing Else Matters by Metallica; Killing in the Name by Rage Against the Machine
- **counted**: Fell on Black Days by Soundgarden; Nutshell by Alice in Chains; Would? by Alice in Chains; High and Dry by Radiohead; Black Hole Sun by Soundgarden; The Pretender by Foo Fighters; Under the Bridge by Red Hot Chili Peppers; 1979 by The Smashing Pumpkins; Californication by Red Hot Chili Peppers; Everlong by Foo Fighters
- **swapped**: Elderly Woman Behind the Counter in a Small Town by Pearl Jam; No Excuses by Alice in Chains; Fell on Black Days by Soundgarden; Heaven Beside You by Alice in Chains; I Sat by the Ocean by Queens of the Stone Age; Babe I’m Gonna Leave You by Led Zeppelin; Oceans by Pearl Jam; Make It Wit Chu by Queens of the Stone Age; Spoonman by Soundgarden; Don’t Cry (alt. lyrics) by Guns N’ Roses
- **filled**: Fell on Black Days by Soundgarden; No Excuses by Alice in Chains; Elderly Woman Behind the Counter in a Small Town by Pearl Jam; Nutshell by Alice in Chains; I Sat by the Ocean by Queens of the Stone Age; Babe I’m Gonna Leave You by Led Zeppelin; Spoonman by Soundgarden; Don’t Cry (alt. lyrics) by Guns N’ Roses; Make It Wit Chu by Queens of the Stone Age; All My Life by Foo Fighters
- **both**: Elderly Woman Behind the Counter in a Small Town by Pearl Jam; No Excuses by Alice in Chains; Fell on Black Days by Soundgarden; Heaven Beside You by Alice in Chains; I Sat by the Ocean by Queens of the Stone Age; Babe I’m Gonna Leave You by Led Zeppelin; Oceans by Pearl Jam; Make It Wit Chu by Queens of the Stone Age; Spoonman by Soundgarden; Don’t Cry (alt. lyrics) by Guns N’ Roses

### Landslide by Fleetwood Mac

- **now**: Wild World by Yusuf; A Horse With No Name by America; Stuck in the Middle With You by Stealers Wheel; Edge of Seventeen by Stevie Nicks; Ooh La La by Faces; Free Fallin’ by Tom Petty; Fire and Rain by James Taylor; You’re So Vain by Carly Simon; American Pie by Don McLean; Hotel California by Eagles
- **counted**: Walkin’ Back to Georgia by Jim Croce; Wildflowers by Tom Petty; Wild World by Yusuf; Into the Mystic by Van Morrison; Edge of Seventeen by Stevie Nicks; Our House by Crosby, Stills, Nash & Young; Helplessly Hoping by Crosby, Stills, Nash & Young; Tiny Dancer by Elton John; Sweet Thing by Van Morrison; Ventura Highway by America
- **swapped**: Walkin’ Back to Georgia by Jim Croce; Wildflowers by Tom Petty; Wild World by Yusuf; Let It Be Me by Ray LaMontagne; Into the Mystic by Van Morrison; Edge of Seventeen by Stevie Nicks; Our House by Crosby, Stills, Nash & Young; Helplessly Hoping by Crosby, Stills, Nash & Young; Tiny Dancer by Elton John; Sweet Thing by Van Morrison
- **filled**: Walkin’ Back to Georgia by Jim Croce; Wild World by Yusuf; Edge of Seventeen by Stevie Nicks; Into the Mystic by Van Morrison; Tiny Dancer by Elton John; Wildflowers by Tom Petty; Ventura Highway by America; Our House by Crosby, Stills, Nash & Young; Helplessly Hoping by Crosby, Stills, Nash & Young; Brown Eyed Girl by Van Morrison
- **both**: Wild World by Yusuf; Edge of Seventeen by Stevie Nicks; Into the Mystic by Van Morrison; Ventura Highway by America; Take It Easy by Eagles; You’re So Vain by Carly Simon; Tiny Dancer by Elton John; Vincent by Don McLean; She’s Always a Woman by Billy Joel; Me and Julio Down by the Schoolyard by Paul Simon

### Going to California by Led Zeppelin

- **now**: Wild World by Yusuf; Ooh La La by Faces; Stuck in the Middle With You by Stealers Wheel; Wish You Were Here by Pink Floyd; A Horse With No Name by America; For What It’s Worth by Buffalo Springfield; My Sweet Lord by George Harrison; Hotel California by Eagles; Paranoid by Black Sabbath; Pink Moon by Nick Drake
- **counted**: Helplessly Hoping by Crosby, Stills, Nash & Young; Into the Mystic by Van Morrison; Little Wing by Jimi Hendrix; All Things Must Pass by George Harrison; I’d Love to Change the World by Ten Years After; The Wind Cries Mary by Jimi Hendrix; Wild Horses by The Rolling Stones; Old Man by Neil Young; America by Simon & Garfunkel; Girl From the North Country by Bob Dylan
- **swapped**: Helplessly Hoping by Crosby, Stills, Nash & Young; Me & Magdalena by The Monkees; Walkin’ Back to Georgia by Jim Croce; Into the Mystic by Van Morrison; Little Wing by Jimi Hendrix; All Things Must Pass by George Harrison; I’d Love to Change the World by Ten Years After; Hard Sun by Eddie Vedder; And It Stoned Me by Van Morrison; Wildflowers by Tom Petty
- **filled**: Helplessly Hoping by Crosby, Stills, Nash & Young; Into the Mystic by Van Morrison; Little Wing by Jimi Hendrix; Wild Horses by The Rolling Stones; Walkin’ Back to Georgia by Jim Croce; I’d Love to Change the World by Ten Years After; Old Man by Neil Young; All Things Must Pass by George Harrison; Me & Magdalena by The Monkees; The Wind Cries Mary by Jimi Hendrix
- **both**: Heart of Gold by Neil Young; Wild World by Yusuf; Helplessly Hoping by Crosby, Stills, Nash & Young; Ooh La La by Faces; Me & Magdalena by The Monkees; Stuck in the Middle With You by Stealers Wheel; Walkin’ Back to Georgia by Jim Croce; Wish You Were Here by Pink Floyd; A Horse With No Name by America; Into the Mystic by Van Morrison

### Midnight by Coldplay

- **now**: Blood Stutter by Handsome Ghost; Dayvan Cowboy by Boards of Canada; All of the People by Panama Wedding; An Ending (Ascent) by Brian Eno; Alone Again by Betty Who; Papua New Guinea by The Future Sound of London; Say Something by A Great Big World; Silence by Delerium; Sweet Ophelia by Zella Day; Little Fluffy Clouds (Seven Inch MK 1) by The Orb
- **counted**: 
- **swapped**: Mess Is Mine by Vance Joy; Dayvan Cowboy by Boards of Canada; Waiting for Love by Avicii; An Ending (Ascent) by Brian Eno; Rather Be by Clean Bandit; Papua New Guinea by The Future Sound of London; Why’d You Only Call Me When You’re High? by Arctic Monkeys; Silence by Delerium; Little Fluffy Clouds (Seven Inch MK 1) by The Orb; Phaedra by Tangerine Dream
- **filled**: Blood Stutter by Handsome Ghost; Dayvan Cowboy by Boards of Canada; All of the People by Panama Wedding; An Ending (Ascent) by Brian Eno; Alone Again by Betty Who; Papua New Guinea by The Future Sound of London; Say Something by A Great Big World; Silence by Delerium; Sweet Ophelia by Zella Day; Little Fluffy Clouds (Seven Inch MK 1) by The Orb
- **both**: Waiting for Love by Avicii; Blood Stutter by Handsome Ghost; Dayvan Cowboy by Boards of Canada; Mess Is Mine by Vance Joy; All of the People by Panama Wedding; An Ending (Ascent) by Brian Eno; Alone Again by Betty Who; Papua New Guinea by The Future Sound of London; Rather Be by Clean Bandit; Say Something by A Great Big World

### I Can't Stop Loving You by Ray Charles

- **now**: The Loco‐Motion by Little Eva; Nothing Compares 2 U by Sinéad O’Connor; I Only Have Eyes for You by The Flamingos; The Twist by Chubby Checker; Will You Love Me Tomorrow by The Shirelles; Crazy by Patsy Cline; Runaround Sue by Dion; When a Man Loves a Woman by Percy Sledge; Cathy’s Clown by The Everly Brothers; Stand by Me by Ben E. King
- **counted**: 
- **swapped**: Bohemian Rhapsody by Queen; A Change Is Gonna Come by Sam Cooke; Respect by Aretha Franklin; (Sittin’ on) The Dock of the Bay by Otis Redding; At Last by Etta James; Johnny B. Goode by Chuck Berry; You Can’t Hurry Love by The Supremes; Superstition by Stevie Wonder; Jailhouse Rock by Elvis Presley; My Girl by The Temptations
- **filled**: The Loco‐Motion by Little Eva; Nothing Compares 2 U by Sinéad O’Connor; I Only Have Eyes for You by The Flamingos; The Twist by Chubby Checker; Will You Love Me Tomorrow by The Shirelles; Crazy by Patsy Cline; Runaround Sue by Dion; When a Man Loves a Woman by Percy Sledge; Cathy’s Clown by The Everly Brothers; Stand by Me by Ben E. King
- **both**: The Loco‐Motion by Little Eva; Bohemian Rhapsody by Queen; Nothing Compares 2 U by Sinéad O’Connor; I Only Have Eyes for You by The Flamingos; The Twist by Chubby Checker; Will You Love Me Tomorrow by The Shirelles; Crazy by Patsy Cline; Runaround Sue by Dion; When a Man Loves a Woman by Percy Sledge; Cathy’s Clown by The Everly Brothers

### Stardust by Willie Nelson

- **now**: Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver
- **counted**: 
- **swapped**: Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver
- **filled**: Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver
- **both**: Are You Sure Hank Done It This Way by Waylon Jennings; Mama Tried by Merle Haggard and The Strangers; Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson; Me and Bobby McGee by Kris Kristofferson; A Love That Will Never Grow Old by Emmylou Harris; I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys; Crazy by Patsy Cline; Hurt by Johnny Cash; Jolene by Dolly Parton; Take Me Home, Country Roads by John Denver

### Lay Lady Lay by Bob Dylan

- **now**: Wild World by Yusuf; The Sound of Silence by Simon & Garfunkel; For What It’s Worth by Buffalo Springfield; Happy Together by The Turtles; It’s Too Late by Carole King; Turn! Turn! Turn! (To Everything There Is a Season) by The Byrds; Helplessly Hoping by Crosby, Stills & Nash; Suzanne by Leonard Cohen; The Night They Drove Old Dixie Down by The Band; Everybody’s Talkin’ (from Midnight Cowboy) by Harry Nilsson
- **counted**: Waterloo Sunset by The Kinks; Helplessly Hoping by Crosby, Stills, Nash & Young; Heart of Gold by Neil Young; For What It’s Worth by Buffalo Springfield; Landslide by Fleetwood Mac
- **swapped**: Tin Man by America; Waterloo Sunset by The Kinks; Helplessly Hoping by Crosby, Stills, Nash & Young; Coyote by Joni Mitchell; If You Could Read My Mind by Gordon Lightfoot; Heart of Gold by Neil Young; Sweet Thing by Van Morrison; Black Water by The Doobie Brothers; So Long, Marianne by Leonard Cohen; America by Simon & Garfunkel
- **filled**: Waterloo Sunset by The Kinks; Tin Man by America; Heart of Gold by Neil Young; Helplessly Hoping by Crosby, Stills, Nash & Young; Coyote by Joni Mitchell; If You Could Read My Mind by Gordon Lightfoot; Sweet Thing by Van Morrison; So Long, Marianne by Leonard Cohen; Black Water by The Doobie Brothers; America by Simon & Garfunkel
- **both**: Wild World by Yusuf; For What It’s Worth by Buffalo Springfield; Sweet Thing by Van Morrison; America by Simon & Garfunkel; Suzanne by Leonard Cohen; Son of a Preacher Man by Dusty Springfield; Tin Man by America; The Sound of Silence by Simon & Garfunkel; Waterloo Sunset by The Kinks; Happy Together by The Turtles

## What each suggests for the songs people rated

### Heavy by The Marías

30 songs on our list.

- **now**: Beanie by Chezile; Californication by Red Hot Chili Peppers; Better in the Dark by Jordana & TV Girl; Let It Be by The Beatles; welcome and goodbye by Dream, Ivory; Bohemian Rhapsody by Queen; Sailor Song by Gigi Perez; Everlong by Foo Fighters; Tek It by CAFUNÉ; Paint It Black by The Rolling Stones
- **counted**: She Won't Go Away by Faye Webster; do i ever cross your mind by sombr; Open My Door by Alice Phoebe Lou; Cologne by beabadoobee; Pretty Boy by The Neighbourhood; Beaches by beabadoobee; Everyone Adores You (At Least I Do) by Matt Maltese; Touch by Cigarettes After Sex; Without You by Strawberry Guy; 4EVER by Clairo
- **swapped**: She Won't Go Away by Faye Webster; Californication by Red Hot Chili Peppers; do i ever cross your mind by sombr; Let It Be by The Beatles; i don’t know you anymore by sombr; Bohemian Rhapsody by Queen; Open My Door by Alice Phoebe Lou; Everlong by Foo Fighters; Back to You by Not for Radio; Paint It Black by The Rolling Stones
- **filled**: do i ever cross your mind by sombr; Californication by Red Hot Chili Peppers; She Won't Go Away by Faye Webster; Let It Be by The Beatles; Cologne by beabadoobee; Bohemian Rhapsody by Queen; Beaches by beabadoobee; Everlong by Foo Fighters; Open My Door by Alice Phoebe Lou; Paint It Black by The Rolling Stones
- **both**: Everyone Adores You (At Least I Do) by Matt Maltese; Cologne by beabadoobee; Juna by Clairo; Beanie by Chezile; Californication by Red Hot Chili Peppers; She Won't Go Away by Faye Webster; Better in the Dark by Jordana & TV Girl; Let It Be by The Beatles; do i ever cross your mind by sombr; welcome and goodbye by Dream, Ivory

### All I Need to Hear by The 1975

6 songs on our list.

- **now**: Anti‐Hero by Taylor Swift; Maroon by Taylor Swift; This Is Why by Paramore; Royals by Lorde; Stressed Out by twenty one pilots; Lilith by Halsey; bad guy by Billie Eilish; Sweater Weather by The Neighbourhood; 7 rings by Ariana Grande; The Mother We Share by CHVRCHES
- **counted**: 
- **swapped**: Backburner by NIKI; Valentine by Laufey; Who Knows by Daniel Caesar; The Man Who Can’t Be Moved by The Script; Mr. Loverman by Ricky Montgomery; Merry Christmas, Please Don’t Call by Bleachers; Royals by Lorde; Stressed Out by twenty one pilots; Lilith by Halsey; bad guy by Billie Eilish
- **filled**: Anti‐Hero by Taylor Swift; Maroon by Taylor Swift; This Is Why by Paramore; Backburner by NIKI; The Man Who Can’t Be Moved by The Script; Valentine by Laufey; Who Knows by Daniel Caesar; Mr. Loverman by Ricky Montgomery; Merry Christmas, Please Don’t Call by Bleachers; Royals by Lorde
- **both**: Anti‐Hero by Taylor Swift; Backburner by NIKI; Maroon by Taylor Swift; Valentine by Laufey; Who Knows by Daniel Caesar; This Is Why by Paramore; The Man Who Can’t Be Moved by The Script; Mr. Loverman by Ricky Montgomery; Merry Christmas, Please Don’t Call by Bleachers; Royals by Lorde

### YUKON by Justin Bieber

30 songs on our list.

- **now**: Counting by Autre Ne Veut; See You Again by Tyler, The Creator feat. Kali Uchis; Lemonade by Internet Money, Gunna & Don Toliver feat. NAV; No Broke Boys by Disco Lines & Tinashe; Waiting All Night by Rudimental feat. Ella Eyre; Beggin for Thread by BANKS; Golden by HUNTR/X (EJAE, AUDREY NUNA & REI AMI) & KPop Demon Hunters Cast; Heavy by Linkin Park feat. Kiiara; Alone by JMSN; Intuition by Selena Gomez & the Scene feat. Eric Bellinger
- **counted**: Man I Need by Olivia Dean; Manchild by Sabrina Carpenter; Ordinary by Alex Warren; DtMF by Bad Bunny; BIRDS OF A FEATHER by Billie Eilish; Dracula (JENNIE remix) by Tame Impala & JENNIE
- **swapped**: Folded by Kehlani; Counting by Autre Ne Veut; The Dead Dance by Lady Gaga; See You Again by Tyler, The Creator feat. Kali Uchis; Nice to Each Other by Olivia Dean; Lemonade by Internet Money, Gunna & Don Toliver feat. NAV; Man I Need by Olivia Dean; No Broke Boys by Disco Lines & Tinashe; What Did I Miss? by Drake; Waiting All Night by Rudimental feat. Ella Eyre
- **filled**: Man I Need by Olivia Dean; Counting by Autre Ne Veut; Folded by Kehlani; See You Again by Tyler, The Creator feat. Kali Uchis; Nice to Each Other by Olivia Dean; Lemonade by Internet Money, Gunna & Don Toliver feat. NAV; Manchild by Sabrina Carpenter; No Broke Boys by Disco Lines & Tinashe; The Dead Dance by Lady Gaga; Waiting All Night by Rudimental feat. Ella Eyre
- **both**: Counting by Autre Ne Veut; Folded by Kehlani; See You Again by Tyler, The Creator feat. Kali Uchis; The Dead Dance by Lady Gaga; Lemonade by Internet Money, Gunna & Don Toliver feat. NAV; Nice to Each Other by Olivia Dean; No Broke Boys by Disco Lines & Tinashe; Man I Need by Olivia Dean; Waiting All Night by Rudimental feat. Ella Eyre; What Did I Miss? by Drake

### 3 Strikes by Terror Jr

3 songs on our list.

- **now**: Somebody Else by VÉRITÉ; Feels by Kiiara; Intention by Kiiara; Final Song by MØ; One Dance by Drake feat. WizKid & Kyla; Bloodstream by Transviolet; Capsize by Frenship & Emily Warren; Do Right by GLADES; All We Know by The Chainsmokers ft. Phoebe Ryan; Hurts So Good by Astrid S
- **counted**: 
- **swapped**: After You by Stray Kids; RUN IT by Stray Kids; Everlong by Foo Fighters; Somebody Else by VÉRITÉ; Bloodstream by Transviolet; Capsize by Frenship & Emily Warren; Do Right by GLADES; All We Know by The Chainsmokers ft. Phoebe Ryan; Hurts So Good by Astrid S; Heavy by Linkin Park feat. Kiiara
- **filled**: Somebody Else by VÉRITÉ; Feels by Kiiara; Intention by Kiiara; Final Song by MØ; One Dance by Drake feat. WizKid & Kyla; After You by Stray Kids; RUN IT by Stray Kids; Everlong by Foo Fighters; Bloodstream by Transviolet; Capsize by Frenship & Emily Warren
- **both**: Somebody Else by VÉRITÉ; After You by Stray Kids; Feels by Kiiara; RUN IT by Stray Kids; Intention by Kiiara; Everlong by Foo Fighters; Final Song by MØ; One Dance by Drake feat. WizKid & Kyla; Bloodstream by Transviolet; Capsize by Frenship & Emily Warren

### LEFT RIGHT by XG

30 songs on our list.

- **now**: PANDORA by MAVE:; Rising by tripleS; Stamp on It by GOT the beat; Sweet Juice by PURPLE KISS; Generation by tripleS; Teddy Bear by STAYC; OMG by NewJeans; Sugarcoat by NATTY; EUNOIA by Billlie; Ditto by NewJeans
- **counted**: Sour Grapes by LE SSERAFIM; EASY by LE SSERAFIM; Bubble Gum by NewJeans; Spicy by aespa; LOVE DIVE by IVE; Drama by aespa; Attention (250 remix) by NewJeans; Debut by KATSEYE; THIS IS FOR by TWICE; I AM by IVE
- **swapped**: ALL I WANNA DO by Jay Park; Better Things by aespa; Teddy Bear by STAYC; Sour Grapes by LE SSERAFIM; EASY by LE SSERAFIM; Bibi Vengeance by BIBI; Bubble Gum by NewJeans; Spicy by aespa; Midas Touch by KISS OF LIFE; LOVE DIVE by IVE
- **filled**: Better Things by aespa; EASY by LE SSERAFIM; ALL I WANNA DO by Jay Park; Sour Grapes by LE SSERAFIM; Bubble Gum by NewJeans; Spicy by aespa; Teddy Bear by STAYC; LOVE DIVE by IVE; Attention (250 remix) by NewJeans; Midas Touch by KISS OF LIFE
- **both**: Teddy Bear by STAYC; Attention by NewJeans; PANDORA by MAVE:; ALL I WANNA DO by Jay Park; Rising by tripleS; Better Things by aespa; Stamp on It by GOT the beat; Sweet Juice by PURPLE KISS; Sour Grapes by LE SSERAFIM; Generation by tripleS

### 365 by Charli xcx

30 songs on our list.

- **now**: HOT TO GO! by Chappell Roan; Girls by The Dare; Red Wine Supernova by Chappell Roan; Angel of My Dreams by JADE; Diet Pepsi by Addison Rae; Espresso by Sabrina Carpenter; Supernova by aespa; Rush by Troye Sivan; Immaterial by SOPHIE; Image by Magdalena Bay
- **counted**: Girls by The Dare; Literal Legend by Ayesha Erotica; What’s the Time Where You Are? by Troye Sivan; TRUST! by Rebecca Black; Liquorice by Azealia Banks; JOYRIDE by Kesha; XXX by Kim Petras; Super Graphic Ultra Modern Girl by Chappell Roan; Aquamarine by Addison Rae; IT GIRL by Aliyah’s Interlude
- **swapped**: Girls by The Dare; Literal Legend by Ayesha Erotica; What’s the Time Where You Are? by Troye Sivan; I Destroyed Disco by The Dare; TRUST! by Rebecca Black; Liquorice by Azealia Banks; JOYRIDE by Kesha; XXX by Kim Petras; Super Graphic Ultra Modern Girl by Chappell Roan; Aquamarine by Addison Rae
- **filled**: Girls by The Dare; Literal Legend by Ayesha Erotica; Super Graphic Ultra Modern Girl by Chappell Roan; Yummy by Ayesha Erotica; Aquamarine by Addison Rae; JOYRIDE by Kesha; NISSAN ALTIMA by Doechii; HOT TO GO! by Chappell Roan; What’s the Time Where You Are? by Troye Sivan; Liquorice by Azealia Banks
- **both**: Girls by The Dare; Super Graphic Ultra Modern Girl by Chappell Roan; BRAND NEW BITCH by COBRAH; Yummy by Ayesha Erotica; After Midnight by Chappell Roan; Literal Legend by Ayesha Erotica; What’s the Time Where You Are? by Troye Sivan; I Destroyed Disco by The Dare; Angel of My Dreams by JADE; TRUST! by Rebecca Black

### Ripples by beabadoobee

15 songs on our list.

- **now**: Attention by NewJeans; Ditto by NewJeans; Valentine by Laufey; All my friends know by PinkPantheress; Falling Behind by Laufey; we fell in love in october by girl in red; Bags by Clairo; Supalonely by BENEE feat. Gus Dapperton; Circle the Drain by Soccer Mommy; Prom Queen by Beach Bunny
- **counted**: 
- **swapped**: Back to You by Not for Radio; seasons by wave to earth; Fragile by Laufey; I Know You by Faye Webster; Paranoia by The Marías; Nobody New by The Marías; Bags by Clairo; 4EVER by Clairo; Kingston by Faye Webster; Who Knows by Daniel Caesar
- **filled**: Back to You by Not for Radio; seasons by wave to earth; Fragile by Laufey; I Know You by Faye Webster; Paranoia by The Marías; Nobody New by The Marías; Bags by Clairo; 4EVER by Clairo; Kingston by Faye Webster; Who Knows by Daniel Caesar
- **both**: Attention by NewJeans; Back to You by Not for Radio; Ditto by NewJeans; seasons by wave to earth; Fragile by Laufey; I Know You by Faye Webster; Paranoia by The Marías; Valentine by Laufey; Nobody New by The Marías; Bags by Clairo

### I Wanna Be Yours by Arctic Monkeys

30 songs on our list.

- **now**: Sex, Drugs, Etc. by Beach Weather; Until I Found You by Stephen Sanchez; I Love You So by The Walters; Shut Up My Moms Calling by Hotel Ugly; we fell in love in october by girl in red; Freaks by Surf Curse; Daylight by David Kushner; Sweater Weather by The Neighbourhood; Apocalypse by Cigarettes After Sex; Romantic Homicide by d4vd
- **counted**: Daddy Issues by The Neighbourhood; You Get Me So High by The Neighbourhood; I Think They Call This Love - Cover by Matthew Ifield; i’m yours by Isabel LaRosa; Romantic Homicide by d4vd; Sex, Drugs, Etc. by Beach Weather; Friends by Chase Atlantic; Love Is a Bitch by Two Feet; we fell in love in october by girl in red; Slow Down by Chase Atlantic
- **swapped**: Daddy Issues by The Neighbourhood; You Get Me So High by The Neighbourhood; girls like me don't cry by thủy; I Think They Call This Love - Cover by Matthew Ifield; i’m yours by Isabel LaRosa; Romantic Homicide by d4vd; Sex, Drugs, Etc. by Beach Weather; Friends by Chase Atlantic; Love Is a Bitch by Two Feet; we fell in love in october by girl in red
- **filled**: Sweater Weather by The Neighbourhood; Daddy Issues by The Neighbourhood; we fell in love in october by girl in red; Apocalypse by Cigarettes After Sex; Sex, Drugs, Etc. by Beach Weather; Romantic Homicide by d4vd; Sailor Song by Gigi Perez; Atlantis (sped up version) by Seafret; End of Beginning by Djo; Friends by Chase Atlantic
- **both**: Sex, Drugs, Etc. by Beach Weather; we fell in love in october by girl in red; Romantic Homicide by d4vd; Daddy Issues by The Neighbourhood; Apocalypse by Cigarettes After Sex; Here With Me by d4vd; Until I Found You by Stephen Sanchez; You Get Me So High by The Neighbourhood; I Love You So by The Walters; girls like me don't cry by thủy

### Hold Me Down by Daniel Caesar

22 songs on our list.

- **now**: Belong to You by Sabrina Claudio; Too Fast by Sonder; Doo Wop (That Thing) by Lauryn Hill; Think About Me by dvsn; I Try by Macy Gray; Brown Sugar by D’Angelo; Crew by GoldLink feat. Brent Faiyaz & Shy Glizzy; Golden by Jill Scott; Talk 2 U by Brent Faiyaz; Ready for Love by India.Arie
- **counted**: Thinkin Bout You by Frank Ocean
- **swapped**: Too Fast by Sonder; Doo Wop (That Thing) by Lauryn Hill; Clouded by Brent Faiyaz; I Try by Macy Gray; C U Girl by Steve Lacy; Brown Sugar by D’Angelo; N Side by Steve Lacy; Golden by Jill Scott; Moon River by Frank Ocean; Ready for Love by India.Arie
- **filled**: Too Fast by Sonder; Doo Wop (That Thing) by Lauryn Hill; Clouded by Brent Faiyaz; I Try by Macy Gray; C U Girl by Steve Lacy; Brown Sugar by D’Angelo; Infrunami by Steve Lacy; Golden by Jill Scott; Thinkin Bout You by Frank Ocean; Ready for Love by India.Arie
- **both**: Too Fast by Sonder; Clouded by Brent Faiyaz; Broken Clocks by SZA; Belong to You by Sabrina Claudio; Doo Wop (That Thing) by Lauryn Hill; Think About Me by dvsn; I Try by Macy Gray; Brown Sugar by D’Angelo; C U Girl by Steve Lacy; Crew by GoldLink feat. Brent Faiyaz & Shy Glizzy

### ALL I WANNA DO by Jay Park

6 songs on our list.

- **now**: REALLY REALLY by WINNER; 달리 (Dally) by Hyolyn feat. GRAY; D (half moon) by DEAN feat. 개코; 아낙네 (FIANCÉ) by MINO; SHINE (Japanese ver.) by PENTAGON; Martini Blue by DPR LIVE; Jasmine by DPR LIVE; MOVE by TAEMIN; And July by Heize feat. DEAN & DJ Friz; Oh NaNa by KARD
- **counted**: 
- **swapped**: Jasmine by DPR LIVE; LEFT RIGHT by XG; LIKEY by TWICE; Bad Boy by Red Velvet; Cool With You by NewJeans; OMG by NewJeans; 한강 (HANGANG) by Hoody; LO-FI by RAVI feat. Sik-K; 달리 (Dally) by Hyolyn feat. GRAY; REALLY REALLY by WINNER
- **filled**: REALLY REALLY by WINNER; 달리 (Dally) by Hyolyn feat. GRAY; D (half moon) by DEAN feat. 개코; 아낙네 (FIANCÉ) by MINO; SHINE (Japanese ver.) by PENTAGON; Martini Blue by DPR LIVE; Jasmine by DPR LIVE; MOVE by TAEMIN; And July by Heize feat. DEAN & DJ Friz; Oh NaNa by KARD
- **both**: Jasmine by DPR LIVE; Bad Boy by Red Velvet; OMG by NewJeans; REALLY REALLY by WINNER; 달리 (Dally) by Hyolyn feat. GRAY; D (half moon) by DEAN feat. 개코; LEFT RIGHT by XG; 아낙네 (FIANCÉ) by MINO; LIKEY by TWICE; SHINE (Japanese ver.) by PENTAGON

### Iris by Goo Goo Dolls

30 songs on our list.

- **now**: She’s So High by Tal Bachman; If You Could Only See by Tonic; Closing Time by Semisonic; Save Tonight by Eagle‐Eye Cherry; One Headlight by The Wallflowers; Wherever You Will Go by The Calling; Two Princes by Spin Doctors; Semi‐Charmed Life by Third Eye Blind; What’s Up by 4 Non Blondes; Kiss Me by Sixpence None the Richer
- **counted**: I’ll Be by Edwin McCain; You and Me by Lifehouse; Run‐Around by Blues Traveler; Push by Matchbox Twenty; Wherever You Will Go by The Calling; The Man Who Can’t Be Moved by The Script; The Way by Fastball; Save Tonight by Eagle‐Eye Cherry; 3AM by Matchbox Twenty; Breakeven by The Script
- **swapped**: You and Me by Lifehouse; I’ll Be by Edwin McCain; Run‐Around by Blues Traveler; Push by Matchbox Twenty; Wherever You Will Go by The Calling; The Man Who Can’t Be Moved by The Script; The Way by Fastball; To the Bone by Pamungkas; Save Tonight by Eagle‐Eye Cherry; 3AM by Matchbox Twenty
- **filled**: You and Me by Lifehouse; Wherever You Will Go by The Calling; Yellow by Coldplay; Run‐Around by Blues Traveler; The Man Who Can’t Be Moved by The Script; I’ll Be by Edwin McCain; Wonderwall (Remastered) by Oasis; Push by Matchbox Twenty; Chasing Cars (live in Toronto) by Snow Patrol; Linger by The Cranberries
- **both**: Wherever You Will Go by The Calling; Save Tonight by Eagle‐Eye Cherry; Mr. Jones by Counting Crows; One Headlight by The Wallflowers; Kiss Me by Sixpence None the Richer; Hey Jealousy by Gin Blossoms; Torn by Natalie Imbruglia; Chasing Cars by Snow Patrol; How to Save a Life by The Fray; You and Me by Lifehouse

### One More Time by Daft Punk

30 songs on our list.

- **now**: D.A.N.C.E. by Justice; Lady (Hear Me Tonight) by Modjo; Safe and Sound by Capital Cities; Move Your Feet by Junior Senior; Nightcall by Kavinsky & Lovefoxxx; Crazy by Gnarls Barkley; Blinding Lights by The Weeknd; Walking on a Dream by Empire of the Sun; Genesis by Justice; Hey Ya! by OutKast
- **counted**: Music Takes You Back by Modjo; Music Sounds Better With You by Stardust; Lady (Hear Me Tonight) by Modjo; Call on Me (radio edit) by Eric Prydz; I Got U by Duke Dumont; Lola's Theme by Shapeshifters; One by Swedish House Mafia; D.A.N.C.E. by Justice; I Feel It Coming by The Weeknd; Kangaroo Court by Capital Cities
- **swapped**: Music Takes You Back by Modjo; Music Sounds Better With You by Stardust; Lady (Hear Me Tonight) by Modjo; Call on Me (radio edit) by Eric Prydz; I Got U by Duke Dumont; Love Generation by Bob Sinclar; My My My by Armand van Helden; D.A.N.C.E. by Justice; Lola's Theme by Shapeshifters; House of Jealous Lovers by The Rapture
- **filled**: Music Takes You Back by Modjo; Lady (Hear Me Tonight) by Modjo; D.A.N.C.E. by Justice; Music Sounds Better With You by Stardust; Call on Me (radio edit) by Eric Prydz; Hey Boy Hey Girl by The Chemical Brothers; I Feel It Coming by The Weeknd; I Got U by Duke Dumont; Right Here, Right Now by Fatboy Slim; Feel So Close by Calvin Harris
- **both**: Lady (Hear Me Tonight) by Modjo; D.A.N.C.E. by Justice; Move Your Feet by Junior Senior; Hey Boy Hey Girl by The Chemical Brothers; Music Takes You Back by Modjo; Safe and Sound by Capital Cities; Music Sounds Better With You by Stardust; Call on Me (radio edit) by Eric Prydz; Nightcall by Kavinsky & Lovefoxxx; I Got U by Duke Dumont
