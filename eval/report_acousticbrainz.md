# Re-ranking name search by AcousticBrainz sound (experiment)

For each test song: up to 30 candidates from the page's lists, re-ranked by how AcousticBrainz says they sound, compared with the page's current top 10. Made by `scripts/test_acousticbrainz.py`. **From deep in the pool**: suggestions the page wouldn't show now.

## off-style (21 songs)

Measured by AcousticBrainz: 16 of 21 test songs, 79% of candidates.

| List | genre overlap | share a genre | variety | from deep in the pool |
|---|---|---|---|---|
| listening | 19% | 45% | 83% | 0% |
| sound (all) | 15% | 39% | 90% | 45% |
| blend (all) | 17% | 41% | 88% | 26% |
| drop-unlike (all) | 18% | 45% | 86% | 19% |
| sound (mood) | 14% | 39% | 89% | 43% |
| blend (mood) | 17% | 42% | 87% | 22% |
| drop-unlike (mood) | 18% | 43% | 86% | 16% |
| sound (genre guesses) | 14% | 38% | 89% | 45% |
| blend (genre guesses) | 16% | 41% | 87% | 24% |
| drop-unlike (genre guesses) | 18% | 44% | 87% | 20% |

## typical (30 songs)

Measured by AcousticBrainz: 28 of 30 test songs, 87% of candidates.

| List | genre overlap | share a genre | variety | from deep in the pool |
|---|---|---|---|---|
| listening | 62% | 97% | 88% | 0% |
| sound (all) | 60% | 97% | 93% | 58% |
| blend (all) | 61% | 97% | 90% | 30% |
| drop-unlike (all) | 61% | 97% | 88% | 25% |
| sound (mood) | 59% | 96% | 93% | 61% |
| blend (mood) | 61% | 97% | 90% | 32% |
| drop-unlike (mood) | 61% | 97% | 88% | 26% |
| sound (genre guesses) | 61% | 97% | 92% | 59% |
| blend (genre guesses) | 62% | 97% | 90% | 33% |
| drop-unlike (genre guesses) | 62% | 97% | 89% | 25% |

## Every song: off-style

### cardigan by Taylor Swift (indie folk (artist mostly pop))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Heather by Conan Gray | ✓ deja vu by Olivia Rodrigo |
| 2 | ✓ ceilings by Lizzy McAlpine | ✓ Heather by Conan Gray |
| 3 | ✓ deja vu by Olivia Rodrigo | ✓ Kyoto by Phoebe Bridgers |
| 4 | ✗ Levitating by Dua Lipa | ✓ Motion Sickness by Phoebe Bridgers |
| 5 | ✓ drivers license by Olivia Rodrigo | ✓ we fell in love in october by girl in red |
| 6 | ✓ Until I Found You by Stephen Sanchez | ✓ Until I Found You by Stephen Sanchez |
| 7 | ✓ Watermelon Sugar by Harry Styles | ✓ Watermelon Sugar by Harry Styles |
| 8 | ✗ Break My Heart by Dua Lipa | ✗ Break My Heart by Dua Lipa |
| 9 | ✓ we fell in love in october by girl in red | ✓ Liability by Lorde |
| 10 | ✓ Kyoto by Phoebe Bridgers | ✓ People Watching by Conan Gray |

### TEXAS HOLD 'EM by Beyoncé (country (artist mostly R&B))

AcousticBrainz doesn't have the song itself: nothing to compare.

### BREAK MY SOUL by Beyoncé (house (artist mostly R&B))

AcousticBrainz doesn't have the song itself: nothing to compare.

### Everything in Its Right Place by Radiohead (electronic (artist mostly rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Where Is My Mind? by Pixies | ✗ In the Aeroplane Over the Sea by Neutral Milk Hotel |
| 2 | ✗ In the Aeroplane Over the Sea by Neutral Milk Hotel | ✓ Black Swan by Thom Yorke |
| 3 | ✓ Harder, Better, Faster, Stronger by Daft Punk | ✗ When You Sleep by My Bloody Valentine |
| 4 | ✓ Enjoy the Silence by Depeche Mode | ✓ Enjoy the Silence by Depeche Mode |
| 5 | ✓ Black Swan by Thom Yorke | ✗ Only Shallow by My Bloody Valentine |
| 6 | ✓ Porcelain by Moby | ✗ Where Is My Mind? by Pixies |
| 7 | ✗ Only Shallow by My Bloody Valentine | ✗ Holland, 1945 by Neutral Milk Hotel |
| 8 | ✓ Invaders Must Die by The Prodigy | ✓ Hey Boy Hey Girl by The Chemical Brothers |
| 9 | ✗ When You Sleep by My Bloody Valentine | ✓ Roads by Portishead |
| 10 | ✓ Jóga by Björk | ✓ Harder, Better, Faster, Stronger by Daft Punk |

### Heartless by Kanye West (synth-pop (artist mostly hip hop))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Reborn by KIDS SEE GHOSTS | ✓ Harder, Better, Faster, Stronger by Daft Punk |
| 2 | ✓ Harder, Better, Faster, Stronger by Daft Punk | ✓ Porcelain by Moby |
| 3 | ✓ 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima | ✓ 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima |
| 4 | ✓ Enjoy the Silence by Depeche Mode | ✓ Reborn by KIDS SEE GHOSTS |
| 5 | ✓ Porcelain by Moby | ✗ family ties by Baby Keem & Kendrick Lamar |
| 6 | ✓ Invaders Must Die by The Prodigy | ✓ Enjoy the Silence by Depeche Mode |
| 7 | ✓ Jóga by Björk | ✓ goosebumps by Travis Scott feat. Kendrick Lamar |
| 8 | ✓ Hey Boy Hey Girl by The Chemical Brothers | ✓ Invaders Must Die by The Prodigy |
| 9 | ✓ Born Slippy by Underworld | ✓ Mask Off by Future |
| 10 | ✗ family ties by Baby Keem & Kendrick Lamar | ✓ Replay by Iyaz |

### Old Town Road by Lil Nas X (country rap (artist mostly pop and hip hop))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ bad guy by Billie Eilish | ✗ bad guy by Billie Eilish |
| 2 | ? Don't by eAeon feat. RM | ✓ Lalala by Y2K & bbno$ |
| 3 | ✓ Hurt by Johnny Cash | ✗ Don’t Call Me Up by Mabel |
| 4 | ✓ On the Road Again by Willie Nelson | ✓ Wow. by Post Malone |
| 5 | ✗ Someone You Loved by Lewis Capaldi | ✓ Hurt by Johnny Cash |
| 6 | ✓ Jolene by Dolly Parton | ✓ Jolene by Dolly Parton |
| 7 | ✓ Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee | ✗ Piece of Your Heart by MEDUZA feat. Goodboys |
| 8 | ✓ Lalala by Y2K & bbno$ | ✓ Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee |
| 9 | ✓ You’re Still the One by Shania Twain | ✗ Someone You Loved by Lewis Capaldi |
| 10 | ✗ Don’t Call Me Up by Mabel | ✓ The Gambler by Kenny Rogers |

### I Had Some Help by Post Malone (country (artist mostly hip hop and pop))

AcousticBrainz doesn't have the song itself: nothing to compare.

### Get Lucky by Daft Punk (disco (artist mostly house))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Royals by Lorde | ✓ Safe and Sound by Capital Cities |
| 2 | ✓ Dancing Queen by ABBA | ✗ Riptide by Vance Joy |
| 3 | ✗ Riptide by Vance Joy | ✓ Dancing Queen by ABBA |
| 4 | ✓ Stayin’ Alive by Bee Gees | ✗ Am I Wrong by Nico & Vinz |
| 5 | ✓ Safe and Sound by Capital Cities | ✗ Royals by Lorde |
| 6 | ✓ Daddy Cool by Boney M. | ✗ Rude by MAGIC! |
| 7 | ✗ Rather Be by Clean Bandit feat. Jess Glynne | ✗ Stressed Out by twenty one pilots |
| 8 | ✓ Hot Stuff by Donna Summer | ✓ Hot Stuff by Donna Summer |
| 9 | ✗ Rude by MAGIC! | ✗ Rather Be by Clean Bandit feat. Jess Glynne |
| 10 | ✓ Upside Down by Diana Ross | ✓ Daddy Cool by Boney M. |

### Love on the Brain by Rihanna (soul (artist mostly pop and R&B))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Starving by Hailee Steinfeld & Grey feat. Zedd | ✗ Starving by Hailee Steinfeld & Grey feat. Zedd |
| 2 | ✓ Superstition by Stevie Wonder | ✓ Respect by Aretha Franklin |
| 3 | ✗ Work From Home by Fifth Harmony feat. Ty Dolla $ign | ✗ PILLOWTALK by ZAYN |
| 4 | ✓ What’s Going On by Marvin Gaye | ✓ What’s Going On by Marvin Gaye |
| 5 | ✗ Issues by Julia Michaels | ✗ Issues by Julia Michaels |
| 6 | ✓ Feeling Good by Nina Simone | ✗ Work From Home by Fifth Harmony feat. Ty Dolla $ign |
| 7 | ✗ PILLOWTALK by ZAYN | ✗ Rockabye by Clean Bandit feat. Sean Paul & Anne‐Marie |
| 8 | ✓ Respect by Aretha Franklin | ✓ Superstition by Stevie Wonder |
| 9 | ✓ Scars to Your Beautiful by Alessia Cara | ✓ Scars to Your Beautiful by Alessia Cara |
| 10 | ✓ Hit the Road Jack by Ray Charles | ✗ It Ain't Me by Kygo & Selena Gomez |

### Shallow by Lady Gaga (country ballad (artist mostly dance-pop))

AcousticBrainz doesn't have the song itself: nothing to compare.

### Another One Bites the Dust by Queen (funk (artist mostly rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Eye of the Tiger by Survivor | ✗ Eye of the Tiger by Survivor |
| 2 | ✗ Take On Me by a‐ha | ✗ Livin’ on a Prayer by Bon Jovi |
| 3 | ✗ Don’t Stop Believin’ by Journey | ✗ Down Under by Men at Work |
| 4 | ✗ Down Under by Men at Work | ✗ Africa by Toto |
| 5 | ✗ Jump by Van Halen | ✓ Wake Me Up Before You Go‐Go by Wham! |
| 6 | ✗ Tainted Love by Soft Cell | ✗ Take On Me by a‐ha |
| 7 | ✗ Your Love by The Outfield | ✗ Don’t Stop Believin’ by Journey |
| 8 | ✗ Africa by Toto | ✗ Jump by Van Halen |
| 9 | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts | ✗ Back in Black by AC/DC |
| 10 | ✗ Livin’ on a Prayer by Bon Jovi | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts |

### Heart of Glass by Blondie (disco (artist mostly new wave))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Echo Beach by Martha and the Muffins | ✗ Don’t You Want Me by The Human League |
| 2 | ✗ Video Killed the Radio Star by The Buggles | ✗ Pump It Up by Elvis Costello |
| 3 | ✗ E=mc² by Big Audio Dynamite | ✗ I Melt With You by Modern English |
| 4 | ✗ My Sharona by The Knack | ✗ Your Love by The Outfield |
| 5 | ✗ Love Shack by The B‐52s | ✗ Echo Beach by Martha and the Muffins |
| 6 | ✗ Cherry Bomb by The Runaways | ✗ E=mc² by Big Audio Dynamite |
| 7 | ✗ Don’t You Want Me by The Human League | ✗ My Sharona by The Knack |
| 8 | ✗ Walk Like an Egyptian by The Bangles | ✗ Love Shack by The B‐52s |
| 9 | ✗ We Got the Beat by The Go‐Go’s | ✗ Down Under by Men at Work |
| 10 | ✗ Making Plans for Nigel by XTC | ✗ Making Plans for Nigel by XTC |

### Miss You by The Rolling Stones (disco (artist mostly rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Stuck in the Middle With You by Stealers Wheel | ✗ Stuck in the Middle With You by Stealers Wheel |
| 2 | ✗ More Than a Feeling by Boston | ✗ More Than a Feeling by Boston |
| 3 | ✗ Long Train Runnin’ by The Doobie Brothers | ✗ The Boys Are Back in Town by Thin Lizzy |
| 4 | ✗ Sunshine of Your Love by Cream | ✗ Long Train Runnin’ by The Doobie Brothers |
| 5 | ✗ The Boys Are Back in Town by Thin Lizzy | ✗ My Sweet Lord by George Harrison |
| 6 | ✗ A Horse With No Name by America | ✗ Dreams by Fleetwood Mac |
| 7 | ✗ My Sweet Lord by George Harrison | ✗ Fortunate Son by Creedence Clearwater Revival |
| 8 | ✗ Dreams by Fleetwood Mac | ✗ Stairway to Heaven by Led Zeppelin |
| 9 | ✗ Sultans of Swing by Dire Straits | ✗ You Shook Me All Night Long by AC/DC |
| 10 | ✗ La Grange by ZZ Top | ✗ Sunshine of Your Love by Cream |

### I Was Made for Lovin' You by KISS (disco (artist mostly hard rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Black Betty by Ram Jam | ✗ Jump by Van Halen |
| 2 | ✗ Poison by Alice Cooper | ✗ Your Love by The Outfield |
| 3 | ✗ Eye of the Tiger by Survivor | ✗ The Final Countdown by Europe |
| 4 | ✗ Jump by Van Halen | ✗ More Than a Feeling by Boston |
| 5 | ✗ We’re Not Gonna Take It by Twisted Sister | ✗ Take On Me by a‐ha |
| 6 | ✗ The Final Countdown by Europe | ✗ Hold the Line by Toto |
| 7 | ✗ Hold the Line by Toto | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts |
| 8 | ✗ More Than a Feeling by Boston | ✗ Poison by Alice Cooper |
| 9 | ✗ Your Love by The Outfield | ✗ Livin’ on a Prayer by Bon Jovi |
| 10 | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts | ✗ New York Groove by Ace Frehley |

### Where Did You Sleep Last Night by Nirvana (folk blues (artist mostly grunge))

AcousticBrainz doesn't have the song itself: nothing to compare.

### Landslide by Fleetwood Mac (folk (artist mostly soft rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Wild World by Yusuf | ✓ Wild World by Yusuf |
| 2 | ✓ A Horse With No Name by America | ✓ A Horse With No Name by America |
| 3 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ Fire and Rain by James Taylor |
| 4 | ✓ Edge of Seventeen by Stevie Nicks | ✓ Ooh La La by Faces |
| 5 | ✓ Ooh La La by Faces | ✓ Your Song by Elton John |
| 6 | ✗ Free Fallin’ by Tom Petty | ✓ Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John |
| 7 | ✓ Fire and Rain by James Taylor | ✓ American Pie by Don McLean |
| 8 | ✓ You’re So Vain by Carly Simon | ✗ The Joker by Steve Miller Band |
| 9 | ✓ American Pie by Don McLean | ✗ Free Fallin’ by Tom Petty |
| 10 | ✗ Hotel California by Eagles | ✓ Vincent by Don McLean |

### Going to California by Led Zeppelin (folk (artist mostly hard rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Wild World by Yusuf | ✓ Ooh La La by Faces |
| 2 | ✓ Ooh La La by Faces | ✓ Wild World by Yusuf |
| 3 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ A Horse With No Name by America |
| 4 | ✗ Wish You Were Here by Pink Floyd | ✗ Wish You Were Here by Pink Floyd |
| 5 | ✓ A Horse With No Name by America | ✗ Landslide by Fleetwood Mac |
| 6 | ✓ For What It’s Worth by Buffalo Springfield | ✗ Hotel California by Eagles |
| 7 | ✓ My Sweet Lord by George Harrison | ✗ Brain Damage by Pink Floyd |
| 8 | ✗ Hotel California by Eagles | ✓ Stuck in the Middle With You by Stealers Wheel |
| 9 | ✗ Paranoid by Black Sabbath | ✓ Imagine by John Lennon |
| 10 | ✓ Pink Moon by Nick Drake | ✗ Baba O’Riley by The Who |

### Midnight by Coldplay (electronic (artist mostly rock))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ? Blood Stutter by Handsome Ghost | ✓ An Ending (Ascent) by Brian Eno |
| 2 | ✓ Dayvan Cowboy by Boards of Canada | ✓ Dayvan Cowboy by Boards of Canada |
| 3 | ? All of the People by Panama Wedding | ✓ Phaedra by Tangerine Dream |
| 4 | ✓ An Ending (Ascent) by Brian Eno | ✗ Say Something by A Great Big World |
| 5 | ✓ Alone Again by Betty Who | ✓ Papua New Guinea by The Future Sound of London |
| 6 | ✓ Papua New Guinea by The Future Sound of London | ✗ Come With Me Now by Kongos |
| 7 | ✗ Say Something by A Great Big World | ✓ Willkommen by Schiller |
| 8 | ✓ Silence by Delerium | ? All of the People by Panama Wedding |
| 9 | ✗ Sweet Ophelia by Zella Day | ✗ Photograph by Ed Sheeran |
| 10 | ✓ Little Fluffy Clouds (Seven Inch MK 1) by The Orb | ✓ Roygbiv by Boards of Canada |

### I Can't Stop Loving You by Ray Charles (country (artist mostly soul))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ The Loco‐Motion by Little Eva | ✗ Nothing Compares 2 U by Sinéad O’Connor |
| 2 | ✗ Nothing Compares 2 U by Sinéad O’Connor | ✗ The Loco‐Motion by Little Eva |
| 3 | ✗ I Only Have Eyes for You by The Flamingos | ✗ When a Man Loves a Woman by Percy Sledge |
| 4 | ✗ The Twist by Chubby Checker | ✗ Runaround Sue by Dion |
| 5 | ✗ Will You Love Me Tomorrow by The Shirelles | ✗ I Only Have Eyes for You by The Flamingos |
| 6 | ✓ Crazy by Patsy Cline | ✓ Cathy’s Clown by The Everly Brothers |
| 7 | ✗ Runaround Sue by Dion | ✗ My Girl by The Temptations |
| 8 | ✗ When a Man Loves a Woman by Percy Sledge | ✓ Crazy by Patsy Cline |
| 9 | ✓ Cathy’s Clown by The Everly Brothers | ✓ I’m Sorry by Brenda Lee |
| 10 | ✗ Stand by Me by Ben E. King | ✗ Will You Love Me Tomorrow by The Shirelles |

### Stardust by Willie Nelson (jazz standard (artist mostly country))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Are You Sure Hank Done It This Way by Waylon Jennings | ✗ A Love That Will Never Grow Old by Emmylou Harris |
| 2 | ✗ Mama Tried by Merle Haggard and The Strangers | ✗ Me and Bobby McGee by Kris Kristofferson |
| 3 | ✗ Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson | ✗ Are You Sure Hank Done It This Way by Waylon Jennings |
| 4 | ✗ Me and Bobby McGee by Kris Kristofferson | ✗ Mama Tried by Merle Haggard and The Strangers |
| 5 | ✗ A Love That Will Never Grow Old by Emmylou Harris | ✗ Crazy by Patsy Cline |
| 6 | ✗ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys | ✗ Hurt by Johnny Cash |
| 7 | ✗ Crazy by Patsy Cline | ✗ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys |
| 8 | ✗ Hurt by Johnny Cash | ✗ Jolene by Dolly Parton |
| 9 | ✗ Jolene by Dolly Parton | ✗ Take Me Home, Country Roads by John Denver |
| 10 | ✗ Take Me Home, Country Roads by John Denver | ✗ Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson |

### Lay Lady Lay by Bob Dylan (country (artist mostly folk))

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✗ Wild World by Yusuf | ✗ Wild World by Yusuf |
| 2 | ✗ The Sound of Silence by Simon & Garfunkel | ✗ The Sound of Silence by Simon & Garfunkel |
| 3 | ✓ For What It’s Worth by Buffalo Springfield | ✗ Happy Together by The Turtles |
| 4 | ✗ Happy Together by The Turtles | ✗ Suzanne by Leonard Cohen |
| 5 | ✗ It’s Too Late by Carole King | ✗ America by Simon & Garfunkel |
| 6 | ✓ Turn! Turn! Turn! (To Everything There Is a Season) by The Byrds | ✗ Helplessly Hoping by Crosby, Stills & Nash |
| 7 | ✗ Helplessly Hoping by Crosby, Stills & Nash | ✗ It’s Too Late by Carole King |
| 8 | ✗ Suzanne by Leonard Cohen | ✗ Son of a Preacher Man by Dusty Springfield |
| 9 | ✓ The Night They Drove Old Dixie Down by The Band | ✓ The Night They Drove Old Dixie Down by The Band |
| 10 | ✗ Everybody’s Talkin’ (from Midnight Cowboy) by Harry Nilsson | ✓ Old Man by Neil Young |

## Every song: typical

### Jolene by Dolly Parton (country)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Take Me Home, Country Roads by John Denver | ✓ Dream a Little Dream of Me by Cass Elliot |
| 2 | ✓ The Gambler by Kenny Rogers | ✓ Take Me Home, Country Roads by John Denver |
| 3 | ✓ Wild World by Yusuf | ✓ Wild World by Yusuf |
| 4 | ✓ You’re So Vain by Carly Simon | ✓ Crazy by Patsy Cline |
| 5 | ✗ Ain’t No Sunshine by Bill Withers | ✓ If You Could Read My Mind by Gordon Lightfoot |
| 6 | ✓ The Devil Went Down to Georgia by The Charlie Daniels Band | ✓ You’re So Vain by Carly Simon |
| 7 | ✓ Dream a Little Dream of Me by Cass Elliot | ✓ The Gambler by Kenny Rogers |
| 8 | ✓ King of the Road by Roger Miller | ✓ Blue Bayou by Linda Ronstadt |
| 9 | ✓ Son of a Preacher Man by Dusty Springfield | ✗ Ain’t No Sunshine by Bill Withers |
| 10 | ✓ Crazy by Patsy Cline | ✓ King of the Road by Roger Miller |

### Ring of Fire by Johnny Cash (country)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Highwayman by The Highwaymen | ✗ Louie Louie by The Kingsmen |
| 2 | ✓ Crazy by Patsy Cline | ✓ Great Balls of Fire by Jerry Lee Lewis |
| 3 | ✓ King of the Road by Roger Miller | ✓ Crazy by Patsy Cline |
| 4 | ✗ Louie Louie by The Kingsmen | ✓ In the Still of the Night by The Five Satins |
| 5 | ✓ In the Still of the Night by The Five Satins | ✓ Fortunate Son by Creedence Clearwater Revival |
| 6 | ✓ Great Balls of Fire by Jerry Lee Lewis | ✓ Take Me Home, Country Roads by John Denver |
| 7 | ✓ Sixteen Tons by Tennessee Ernie Ford | ✓ King of the Road by Roger Miller |
| 8 | ✓ Big Iron by Marty Robbins | ✓ Big Iron by Marty Robbins |
| 9 | ✓ Take Me Home, Country Roads by John Denver | ✓ Bad Moon Rising by Creedence Clearwater Revival |
| 10 | ✓ For What It’s Worth by Buffalo Springfield | ✓ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys |

### Slow Burn by Kacey Musgraves (country pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Light On by Maggie Rogers | ✓ So Hot You’re Hurting My Feelings by Caroline Polachek |
| 2 | ✓ Nobody by Mitski | ✓ The Bones by Maren Morris |
| 3 | ✓ The Bones by Maren Morris | ✓ Andromeda by Weyes Blood |
| 4 | ✓ So Hot You’re Hurting My Feelings by Caroline Polachek | ✓ Light On by Maggie Rogers |
| 5 | ✓ Juice by Lizzo | ✓ Texas Sun by Khruangbin, Leon Bridges & Austin Jenkins |
| 6 | ✓ MALAMENTE (Cap.1: Augurio) by ROSALÍA | ✓ July by Noah Cyrus |
| 7 | ✓ Say It by Maggie Rogers | ✓ I Could Use a Love Song by Maren Morris |
| 8 | ✓ Andromeda by Weyes Blood | ✓ Nobody by Mitski |
| 9 | ✓ July by Noah Cyrus | ✓ MALAMENTE (Cap.1: Augurio) by ROSALÍA |
| 10 | ✓ 7 rings by Ariana Grande | ✓ cellophane by FKA twigs |

### Karma Police by Radiohead (alternative rock)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Where Is My Mind? by Pixies | ✓ Losing My Religion by R.E.M. |
| 2 | ✓ Song 2 by Blur | ✓ Wonderwall by Oasis |
| 3 | ✓ Bitter Sweet Symphony by The Verve | ✓ Bitter Sweet Symphony by The Verve |
| 4 | ✓ Losing My Religion by R.E.M. | ✓ Everlong by Foo Fighters |
| 5 | ✓ 1979 by The Smashing Pumpkins | ✓ Under the Bridge by Red Hot Chili Peppers |
| 6 | ✓ Fade Into You by Mazzy Star | ✓ Fade Into You by Mazzy Star |
| 7 | ✓ Black Hole Sun by Soundgarden | ✓ Where Is My Mind? by Pixies |
| 8 | ✓ Wonderwall by Oasis | ✓ Song 2 by Blur |
| 9 | ✓ Everlong by Foo Fighters | ✓ No One Knows by Queens of the Stone Age |
| 10 | ✓ Loser by Beck | ✓ Don’t Look Back in Anger by Oasis |

### Smells Like Teen Spirit by Nirvana (grunge)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Black Hole Sun by Soundgarden | ✓ Black Hole Sun by Soundgarden |
| 2 | ✓ Killing in the Name by Rage Against the Machine | ✓ Everlong by Foo Fighters |
| 3 | ✓ Song 2 by Blur | ✓ Song 2 by Blur |
| 4 | ✓ Everlong by Foo Fighters | ✓ Even Flow by Pearl Jam |
| 5 | ✓ Seven Nation Army by The White Stripes | ✓ Seven Nation Army by The White Stripes |
| 6 | ✓ Wonderwall by Oasis | ✓ Basket Case by Green Day |
| 7 | ✓ Zombie by The Cranberries | ✓ Killing in the Name by Rage Against the Machine |
| 8 | ✓ No Rain by Blind Melon | ✓ Wonderwall by Oasis |
| 9 | ✓ Enter Sandman by Metallica | ✓ Plush by Stone Temple Pilots |
| 10 | ✓ Basket Case by Green Day | ✓ Sweet Child o’ Mine by Guns N’ Roses |

### Dreams by Fleetwood Mac (soft rock)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ Everybody Wants to Rule the World by Tears for Fears |
| 2 | ✓ A Horse With No Name by America | ✓ Stuck in the Middle With You by Stealers Wheel |
| 3 | ✓ Hotel California by Eagles | ✓ Edge of Seventeen by Stevie Nicks |
| 4 | ✓ Edge of Seventeen by Stevie Nicks | ✓ You’re So Vain by Carly Simon |
| 5 | ✓ Baby Come Back by Player | ✓ My Sweet Lord by George Harrison |
| 6 | ✓ Everybody Wants to Rule the World by Tears for Fears | ✓ Reelin’ In the Years by Steely Dan |
| 7 | ✓ Sultans of Swing by Dire Straits | ✓ Sultans of Swing by Dire Straits |
| 8 | ✓ You’re So Vain by Carly Simon | ✓ Hotel California by Eagles |
| 9 | ✓ My Sweet Lord by George Harrison | ✓ A Horse With No Name by America |
| 10 | ✓ Don’t Stop Believin’ by Journey | ✓ September by Earth, Wind & Fire |

### Wonderwall by Oasis (britpop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Bitter Sweet Symphony by The Verve | ✓ Bitter Sweet Symphony by The Verve |
| 2 | ✓ Song 2 by Blur | ✓ Save Tonight by Eagle‐Eye Cherry |
| 3 | ✓ What’s My Age Again? by blink‐182 | ✓ No Rain by Blind Melon |
| 4 | ✓ What’s Up by 4 Non Blondes | ✓ Torn by Natalie Imbruglia |
| 5 | ✓ Losing My Religion by R.E.M. | ✓ You Get What You Give by New Radicals |
| 6 | ✓ No Rain by Blind Melon | ✓ Closing Time by Semisonic |
| 7 | ✓ Two Princes by Spin Doctors | ✓ Zombie by The Cranberries |
| 8 | ✓ Save Tonight by Eagle‐Eye Cherry | ✓ Losing My Religion by R.E.M. |
| 9 | ✓ Smells Like Teen Spirit by Nirvana | ✓ Song 2 by Blur |
| 10 | ✓ Zombie by The Cranberries | ✓ All Star by Smash Mouth |

### Master of Puppets by Metallica (thrash metal)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Symphony of Destruction by Megadeth | ✓ Walk by Pantera |
| 2 | ✓ Cowboys From Hell by Pantera | ✓ Symphony of Destruction by Megadeth |
| 3 | ✓ Raining Blood by Slayer | ✓ Ace of Spades by Motörhead |
| 4 | ✓ Ace of Spades by Motörhead | ✓ Angel of Death by Slayer |
| 5 | ✓ Walk by Pantera | ✓ Rainbow in the Dark by Dio |
| 6 | ✓ Breaking the Law by Judas Priest | ✓ Toxicity by System of a Down |
| 7 | ✓ Paranoid by Black Sabbath | ✓ Cowboys From Hell by Pantera |
| 8 | ✓ The Trooper by Iron Maiden | ✓ Crazy Train by Ozzy Osbourne |
| 9 | ✓ Holy Diver by Dio | ✓ Holy Diver by Dio |
| 10 | ✓ The Number of the Beast by Iron Maiden | ✓ Painkiller by Judas Priest |

### Blitzkrieg Bop by Ramones (punk)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Anarchy in the U.K. by Sex Pistols | ✓ Amoeba by Adolescents |
| 2 | ✓ Blank Generation by Richard Hell & the Voidoids | ✓ Alternative Ulster by Stiff Little Fingers |
| 3 | ✓ Sonic Reducer by Dead Boys | ✓ Sonic Reducer by Dead Boys |
| 4 | ✓ Amoeba by Adolescents | ✓ Should I Stay or Should I Go by The Clash |
| 5 | ✓ London Calling by The Clash | ✓ Blank Generation by Richard Hell & the Voidoids |
| 6 | ✓ Cherry Bomb by The Runaways | ✓ Cherry Bomb by The Runaways |
| 7 | ✓ What’s My Age Again? by blink‐182 | ✓ God Save the Queen by Sex Pistols |
| 8 | ✓ Alternative Ulster by Stiff Little Fingers | ✓ Anarchy in the U.K. by Sex Pistols |
| 9 | ✓ God Save the Queen by Sex Pistols | ✓ New Rose by The Damned |
| 10 | ✓ Teenage Kicks by The Undertones | ✓ London Calling by The Clash |

### Johnny B. Goode by Chuck Berry (rock and roll)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Great Balls of Fire by Jerry Lee Lewis | ✓ La bamba by Ritchie Valens |
| 2 | ✓ Summertime Blues by Eddie Cochran | ✓ Runaround Sue by Dion |
| 3 | ✓ Tutti Frutti by Little Richard | ✓ C’mon Everybody by Eddie Cochran |
| 4 | ✓ La bamba by Ritchie Valens | ✓ Summertime Blues by Eddie Cochran |
| 5 | ✓ Runaway by Del Shannon | ✓ Louie Louie by The Kingsmen |
| 6 | ✓ Green Onions by Booker T. & the MG’s | ✓ Runaway by Del Shannon |
| 7 | ✓ Louie Louie by The Kingsmen | ✓ Rock Around the Clock by Bill Haley and His Comets |
| 8 | ✓ C’mon Everybody by Eddie Cochran | ✓ Great Balls of Fire by Jerry Lee Lewis |
| 9 | ✓ Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps | ✓ Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps |
| 10 | ✓ Good Golly Miss Molly by Little Richard | ✓ Tutti Frutti by Little Richard |

### Billie Jean by Michael Jackson (pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Take On Me by a‐ha | ✓ Maniac by Michael Sembello |
| 2 | ✓ No One by Alicia Keys | ✓ Forever by Chris Brown |
| 3 | ✓ Maniac by Michael Sembello | ✓ Scream by Usher |
| 4 | ✓ Scream by Usher | ✓ Family Affair by Mary J. Blige |
| 5 | ✓ Never Gonna Give You Up by Rick Astley | ✓ Africa by Toto |
| 6 | ✓ Forever by Chris Brown | ✓ No One by Alicia Keys |
| 7 | ✓ Africa by Toto | ✓ Take On Me by a‐ha |
| 8 | ✓ Milkshake by Kelis | ✓ No Scrubs by TLC |
| 9 | ✓ Self Control by Laura Branigan | ✓ Bette Davis Eyes by Kim Carnes |
| 10 | ✓ I Will Always Love You by Whitney Houston | ✓ Tainted Love by Soft Cell |

### Blinding Lights by The Weeknd (synth-pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Dance Monkey by Tones and I | ✓ Don’t Start Now by Dua Lipa |
| 2 | ✓ Enjoy the Silence by Depeche Mode | ✓ Levitating by Dua Lipa |
| 3 | ✓ Don’t Start Now by Dua Lipa | ✓ Sweet Dreams (Are Made of This) by Eurythmics |
| 4 | ✓ Sweet Dreams (Are Made of This) by Eurythmics | ✓ Dance Monkey by Tones and I |
| 5 | ✓ Roses (Imanbek remix) by SAINt JHN | ✓ Roses (Imanbek remix) by SAINt JHN |
| 6 | ✓ It’s a Sin by Pet Shop Boys | ✓ It’s a Sin by Pet Shop Boys |
| 7 | ✓ Levitating by Dua Lipa | ✓ Blueberry Faygo by Lil Mosey |
| 8 | ✓ Falling by Trevor Daniel | ✓ ROXANNE by Arizona Zervas |
| 9 | ✓ Tainted Love by Soft Cell | ✓ Enjoy the Silence by Depeche Mode |
| 10 | ✓ ROXANNE by Arizona Zervas | ✓ ily (i love you baby) by Surf Mesa feat. Emilee |

### Shake It Off by Taylor Swift (pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ All About That Bass by Meghan Trainor | ✓ All About That Bass by Meghan Trainor |
| 2 | ✓ Rude by MAGIC! | ✓ Rude by MAGIC! |
| 3 | ✓ Cake by the Ocean by DNCE | ✓ Cool Kids by Echosmith |
| 4 | ✓ Cool Kids by Echosmith | ✓ Classic by MKTO |
| 5 | ✓ Work From Home by Fifth Harmony feat. Ty Dolla $ign | ✓ Lips Are Movin by Meghan Trainor |
| 6 | ✓ Classic by MKTO | ✓ Shower by Becky G |
| 7 | ✓ Best Day of My Life by American Authors | ✓ Sweet but Psycho by Ava Max |
| 8 | ✓ Am I Wrong by Nico & Vinz | ✓ Levitating by Dua Lipa |
| 9 | ✓ Budapest by George Ezra | ✓ Cake by the Ocean by DNCE |
| 10 | ✓ Riptide by Vance Joy | ✓ Best Day of My Life by American Authors |

### Fade Into You by Mazzy Star (dream pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Apocalypse by Cigarettes After Sex | ✓ Where Is My Mind? by Pixies |
| 2 | ✓ Nothing’s Gonna Hurt You Baby by Cigarettes After Sex | ✓ Nothing’s Gonna Hurt You Baby by Cigarettes After Sex |
| 3 | ✓ Motion Sickness by Phoebe Bridgers | ✓ Between the Bars by Elliott Smith |
| 4 | ✓ Alison by Slowdive | ✓ Cannonball by The Breeders |
| 5 | ✓ Duvet by bôa | ✓ Motion Sickness by Phoebe Bridgers |
| 6 | ✓ The Night We Met by Lord Huron | ✓ Sweet Jane by Cowboy Junkies |
| 7 | ✓ Cherry‐Coloured Funk by Cocteau Twins | ✓ Linger by The Cranberries |
| 8 | ✓ Here’s Where the Story Ends by The Sundays | ✓ Apocalypse by Cigarettes After Sex |
| 9 | ✓ Where Is My Mind? by Pixies | ✓ The Night We Met by Lord Huron |
| 10 | ✓ When the Sun Hits by Slowdive | ✓ There Is a Light That Never Goes Out by The Smiths |

### Teardrop by Massive Attack (trip hop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ In the Waiting Line by Zero 7 | ✓ Glory Box by Portishead |
| 2 | ✓ Glory Box by Portishead | ✓ The Sea by Morcheeba |
| 3 | ✓ Roads by Portishead | ✓ Porcelain by Moby |
| 4 | ✓ Breathe by Télépopmusik | ✓ Hell Is Round the Corner by Tricky |
| 5 | ✓ The Sea by Morcheeba | ✓ At the River by Groove Armada |
| 6 | ✓ 6 Underground by Sneaker Pimps | ✓ Midnight in a Perfect World by DJ Shadow |
| 7 | ✓ Lebanese Blonde by Thievery Corporation | ✓ Mad About You by Hooverphonic |
| 8 | ✓ Porcelain by Moby | ✓ In the Waiting Line by Zero 7 |
| 9 | ✓ Hell Is Round the Corner by Tricky | ✓ Breathe by Télépopmusik |
| 10 | ✓ You Wish by Nightmares on Wax | ✓ You Wish by Nightmares on Wax |

### One More Time by Daft Punk (house)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ D.A.N.C.E. by Justice | ✓ Safe and Sound by Capital Cities |
| 2 | ✓ Lady (Hear Me Tonight) by Modjo | ✗ Crazy by Gnarls Barkley |
| 3 | ✓ Safe and Sound by Capital Cities | ✓ Levels by Avicii |
| 4 | ✓ Move Your Feet by Junior Senior | ✓ Blinding Lights by The Weeknd |
| 5 | ✓ Nightcall by Kavinsky & Lovefoxxx | ✓ Walking on a Dream by Empire of the Sun |
| 6 | ✗ Crazy by Gnarls Barkley | ✓ Move Your Feet by Junior Senior |
| 7 | ✓ Blinding Lights by The Weeknd | ✓ Paper Planes by M.I.A. |
| 8 | ✓ Walking on a Dream by Empire of the Sun | ✓ D.A.N.C.E. by Justice |
| 9 | ✓ Genesis by Justice | ✓ Lady (Hear Me Tonight) by Modjo |
| 10 | ✗ Hey Ya! by OutKast | ✓ Take Me Out by Franz Ferdinand |

### Windowlicker by Aphex Twin (idm)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ I Wanna Be Your STD by Jimmy Edgar | ✓ Polygon Window by Polygon Window |
| 2 | ✓ LFO (Leeds Warehouse mix) by LFO | ✓ Atlas by Battles |
| 3 | ✓ Roygbiv by Boards of Canada | ✓ Gantz Graf by Autechre |
| 4 | ✓ I Love Acid by Luke Vibert | ✓ Dayvan Cowboy by Boards of Canada |
| 5 | ✓ My Red Hot Car by Squarepusher | ✓ Little Fluffy Clouds by The Orb |
| 6 | ✓ Eyen by Plaid feat. Benet Walsh | ✓ I Wanna Be Your STD by Jimmy Edgar |
| 7 | ✓ Polygon Window by Polygon Window | ✓ Roygbiv by Boards of Canada |
| 8 | ✓ Atlas by Battles | ✓ Eyen by Plaid feat. Benet Walsh |
| 9 | ✓ Dayvan Cowboy by Boards of Canada | ✓ I Love Acid by Luke Vibert |
| 10 | ✓ Herzog by Clark | ✓ Tender Buttons by Broadcast |

### Lose Yourself by Eminem (hip hop)

AcousticBrainz doesn't have the song itself: nothing to compare.

### Juicy by The Notorious B.I.G. (hip hop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ C.R.E.A.M. by Wu‐Tang Clan | ✓ Get Money by Junior M.A.F.I.A. |
| 2 | ✓ It Was a Good Day by Ice Cube | ✓ It Was a Good Day by Ice Cube |
| 3 | ✓ Get Money by Junior M.A.F.I.A. | ✓ No Diggity by Blackstreet |
| 4 | ✓ Regulate by Warren G | ✓ Ms. Fat Booty by Mos Def |
| 5 | ✓ Shook Ones Pt. II by Mobb Deep | ✓ The Next Episode by Dr. Dre |
| 6 | ✓ Ms. Fat Booty by Mos Def | ✓ Boyz-N-The-Hood by Eazy‐E |
| 7 | ✓ I Got 5 on It by Luniz | ✓ Still D.R.E. by Dr. Dre feat. Snoop Dogg |
| 8 | ✓ Protect Ya Neck by Wu‐Tang Clan | ✓ C.R.E.A.M. by Wu‐Tang Clan |
| 9 | ✓ No Diggity by Blackstreet | ✓ Jump Around by House of Pain |
| 10 | ✓ Survival of the Fittest by Mobb Deep | ✓ Shimmy Shimmy Ya by Ol’ Dirty Bastard |

### HUMBLE. by Kendrick Lamar (hip hop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ XO TOUR Llif3 by Lil Uzi Vert | ✓ XO TOUR Llif3 by Lil Uzi Vert |
| 2 | ✓ iSpy by KYLE feat. Lil Yachty | ✓ Mask Off by Future |
| 3 | ✓ Mask Off by Future | ✓ Congratulations by Post Malone feat. Quavo |
| 4 | ? Like by Future 3 | ✓ Magnolia by Playboi Carti |
| 5 | ✓ Congratulations by Post Malone feat. Quavo | ✓ Look at Me! by XXXTENTACION |
| 6 | ✓ King’s Dead by Jay Rock feat. Future | ✓ BUTTERFLY EFFECT by Travis Scott |
| 7 | ✓ Panda by Desiigner | ✓ Panda by Desiigner |
| 8 | ✓ Gucci Gang by Lil Pump | ✓ Bank Account by 21 Savage |
| 9 | ✓ rockstar by Post Malone | ✓ iSpy by KYLE feat. Lil Yachty |
| 10 | ✓ Strip That Down by Liam Payne feat. Quavo | ✓ SICKO MODE by Travis Scott |

### Superstition by Stevie Wonder (funk)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ September by Earth, Wind & Fire | ✓ Respect by Aretha Franklin |
| 2 | ✓ Spirit in the Sky by Norman Greenbaum | ✓ Stuck in the Middle With You by Stealers Wheel |
| 3 | ✓ Play That Funky Music by Wild Cherry | ✓ September by Earth, Wind & Fire |
| 4 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ Let’s Stay Together by Al Green |
| 5 | ✓ (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson | ✓ War by Edwin Starr |
| 6 | ✓ I Want You Back by The Jackson 5 | ✓ You Can’t Hurry Love by The Supremes |
| 7 | ✓ Respect by Aretha Franklin | ✓ Spirit in the Sky by Norman Greenbaum |
| 8 | ✓ Green Onions by Booker T. & the MG’s | ✓ Low Rider by War |
| 9 | ✓ Love Train by The O’Jays | ✓ My Girl by The Temptations |
| 10 | ✓ My Girl by The Temptations | ✓ Green Onions by Booker T. & the MG’s |

### Respect by Aretha Franklin (soul)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Soul Man by Sam & Dave | ✓ Land of 1000 Dances by Wilson Pickett |
| 2 | ✓ Sweet Soul Music by Arthur Conley | ✓ Walk Right In by The Rooftop Singers |
| 3 | ✓ Walk Right In by The Rooftop Singers | ✓ Green Onions by Booker T. & the MG’s |
| 4 | ✓ Land of 1000 Dances by Wilson Pickett | ✓ Sweet Soul Music by Arthur Conley |
| 5 | ✓ (I Don't Know Why) But I Do by Clarence “Frogman” Henry | ✓ (I Don't Know Why) But I Do by Clarence “Frogman” Henry |
| 6 | ✓ Green Onions by Booker T. & the MG’s | ✗ Be My Baby by The Ronettes |
| 7 | ✓ (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson | ✗ Sugar, Sugar by The Archies |
| 8 | ✓ My Girl by The Temptations | ✓ My Girl by The Temptations |
| 9 | ✗ Sugar, Sugar by The Archies | ✓ Love Train by The O’Jays |
| 10 | ✓ Stand by Me by Ben E. King | ✓ Knock on Wood by Eddie Floyd |

### What's Going On by Marvin Gaye (soul)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Smiling Faces Sometimes by The Undisputed Truth | ✓ My Girl by The Temptations |
| 2 | ✓ What Becomes of the Broken Hearted by Jimmy Ruffin | ✓ Respect by Aretha Franklin |
| 3 | ✓ Let’s Stay Together by Al Green | ✓ Smiling Faces Sometimes by The Undisputed Truth |
| 4 | ✓ Respect by Aretha Franklin | ✓ War by Edwin Starr |
| 5 | ✓ War by Edwin Starr | ✓ Midnight Train to Georgia by Gladys Knight & the Pips |
| 6 | ✓ Ain’t No Sunshine by Bill Withers | ✓ Ain’t No Sunshine by Bill Withers |
| 7 | ✓ My Girl by The Temptations | ✓ The Tears of a Clown by Smokey Robinson & The Miracles |
| 8 | ✓ A Change Is Gonna Come by Sam Cooke | ✓ Let’s Stay Together by Al Green |
| 9 | ✓ Midnight Train to Georgia by Gladys Knight & the Pips | ✓ When a Man Loves a Woman by Percy Sledge |
| 10 | ✓ People Get Ready by The Impressions | ✓ You Can’t Hurry Love by The Supremes |

### So What by Miles Davis (jazz)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ ’Round Midnight by Miles Davis Quintet | ✓ ’Round Midnight by Miles Davis Quintet |
| 2 | ✓ Take Five by Dave Brubeck Quartet | ✓ Goodbye Pork Pie Hat by Charles Mingus |
| 3 | ✓ Goodbye Pork Pie Hat by Charles Mingus | ✓ There’ll Never Be Another You by Lester Young |
| 4 | ✓ Moanin' by Art Blakey & The Jazz Messengers | ✓ Dedicated to You by Freddie Hubbard |
| 5 | ✓ Take Five by Dave Brubeck | ✓ Stolen Moments by Oliver Nelson |
| 6 | ✓ Dedicated to You by Freddie Hubbard | ✓ Take Five by Dave Brubeck Quartet |
| 7 | ✓ Watermelon Man by Herbie Hancock | ✓ Lonely Woman by Ornette Coleman |
| 8 | ✓ Django by Grant Green | ✓ Watermelon Man by Herbie Hancock |
| 9 | ✓ Monk’s Dream by Thelonious Monk Trio | ✓ Django by Grant Green |
| 10 | ✓ Stolen Moments by Oliver Nelson | ✓ Infant Eyes by Wayne Shorter |

### Take Five by Dave Brubeck Quartet (jazz)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard | ✓ Goodbye Pork Pie Hat by Charles Mingus |
| 2 | ✓ Our Love Is Here to Stay by Marcus Roberts | ✓ Tranquillity by Bobby Hutcherson |
| 3 | ✓ It Never Entered My Mind by Mulgrew Miller & Wingspan | ✓ It Never Entered My Mind by Mulgrew Miller & Wingspan |
| 4 | ✓ They Didn’t Believe Me by Beegie Adair | ✓ Our Love Is Here to Stay by Marcus Roberts |
| 5 | ✓ My Romance by Gene Ammons | ✓ Polka Dots and Moonbeams by Bud Powell |
| 6 | ✓ Goodbye Pork Pie Hat by Charles Mingus | ✓ I Got It Bad and That Ain’t Good by The Oscar Peterson Trio |
| 7 | ✓ I Got It Bad and That Ain’t Good by The Oscar Peterson Trio | ✓ Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard |
| 8 | ✓ Moanin' by Art Blakey & The Jazz Messengers | ✓ My Romance by Gene Ammons |
| 9 | ✓ Tranquillity by Bobby Hutcherson | ✓ In Your Own Sweet Way by Wes Montgomery |
| 10 | ✓ When It’s Sleepytime Down South by Wynton Marsalis | ✓ So What by Miles Davis |

### The Thrill Is Gone by B.B. King (blues)

AcousticBrainz doesn't have the song itself: nothing to compare.

### Three Little Birds by Bob Marley & The Wailers (reggae)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Get Up, Stand Up by The Wailers | ✓ Get Up, Stand Up by The Wailers |
| 2 | ✓ I Shot the Sheriff by The Wailers | ✓ Riptide by Vance Joy |
| 3 | ✓ Riptide by Vance Joy | ✓ You Can Get It If You Really Want by Jimmy Cliff |
| 4 | ✓ Legalize It by Peter Tosh | ✓ I Shot the Sheriff by The Wailers |
| 5 | ✓ Don’t Worry, Be Happy by Bobby McFerrin | ✓ Night Nurse by Gregory Isaacs |
| 6 | ✓ Pass the Dutchie by Musical Youth | ✓ Legalize It by Peter Tosh |
| 7 | ✓ You Can Get It If You Really Want by Jimmy Cliff | ✓ 54-46 Was My Number by Toots & The Maytals |
| 8 | ✓ Night Nurse by Gregory Isaacs | ✓ Israelites by Desmond Dekker |
| 9 | ✓ The Harder They Come by Jimmy Cliff | ✓ Don’t Worry, Be Happy by Bobby McFerrin |
| 10 | ✓ The International Herb by Culture | ✓ One Draw by Rita Marley |

### Blowin' in the Wind by Bob Dylan (folk)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ For What It’s Worth by Buffalo Springfield | ✓ The Sound of Silence by Simon & Garfunkel |
| 2 | ✓ Be My Baby by The Ronettes | ✗ People Get Ready by The Impressions |
| 3 | ✗ People Get Ready by The Impressions | ✓ Imagine by John Lennon |
| 4 | ✓ The Sound of Silence by Simon & Garfunkel | ✓ Suzanne by Leonard Cohen |
| 5 | ✗ A Change Is Gonna Come by Sam Cooke | ✗ A Change Is Gonna Come by Sam Cooke |
| 6 | ✓ Imagine by John Lennon | ✓ I Walk the Line by Johnny Cash |
| 7 | ✓ Johnny B. Goode by Chuck Berry | ✓ Be My Baby by The Ronettes |
| 8 | ✓ London Calling by The Clash | ✓ Mr. Tambourine Man by The Byrds |
| 9 | ✓ Sittin' On The Dock Of The Bay by Otis Redding | ✓ London Calling by The Clash |
| 10 | ✓ Fortunate Son by Creedence Clearwater Revival | ✗ Respect by Aretha Franklin |

### Fast Car by Tracy Chapman (folk pop)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ Nothing Compares 2 U by Sinéad O’Connor | ✓ Nothing Compares 2 U by Sinéad O’Connor |
| 2 | ✓ Let Her Go by Passenger | ✓ Save Tonight by Eagle‐Eye Cherry |
| 3 | ✓ Free Fallin’ by Tom Petty | ✓ Free Fallin’ by Tom Petty |
| 4 | ✓ Don’t Dream It’s Over by Crowded House | ✓ In the Air Tonight by Phil Collins |
| 5 | ✓ Down Under by Men at Work | ✓ Don’t Dream It’s Over by Crowded House |
| 6 | ✓ I’m Gonna Be (500 Miles) by The Proclaimers | ✓ Eye of the Tiger by Survivor |
| 7 | ✓ Save Tonight by Eagle‐Eye Cherry | ✓ Let Her Go by Passenger |
| 8 | ✗ Stand by Me by Ben E. King | ✓ Kiss Me by Sixpence None the Richer |
| 9 | ✓ Take On Me by a‐ha | ✓ I’m Gonna Be (500 Miles) by The Proclaimers |
| 10 | ✓ Time After Time by Cyndi Lauper | ✓ You Can Call Me Al by Paul Simon |

### Chan Chan by Buena Vista Social Club (son cubano)

| # | Now shown | Blend (mood) |
|---|---|---|
| 1 | ✓ La camisa negra by Juanes | ✓ Mandinga by Rubén González |
| 2 | ✓ Mandinga by Rubén González | ? Tuyo by Rodrigo Amarante |
| 3 | ✓ Amor verdadero by Afro-Cuban All Stars | ✓ Amor verdadero by Afro-Cuban All Stars |
| 4 | ? Tuyo by Rodrigo Amarante | ✓ Bruca maniguá by Ibrahim Ferrer |
| 5 | ✗ Rain Over Me by Pitbull featuring Marc Anthony | ✗ Le vent nous portera by Noir Désir |
| 6 | ✓ La vida es un carnaval by Celia Cruz | ✓ La camisa negra by Juanes |
| 7 | ✓ ¿Dónde estabas tú? by Omara Portuondo | ✓ Tamacun by Rodrigo y Gabriela |
| 8 | ✓ Labios compartidos by Maná | ✗ A Horse With No Name by America |
| 9 | ✓ Bamboleo by Gipsy Kings | ✓ Acalanto by Ivan Lins |
| 10 | ✓ Oye como va by Tito Puente | ✓ Labios compartidos by Maná |
