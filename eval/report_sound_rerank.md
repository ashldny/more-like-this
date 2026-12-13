# Re-ranking name search by sound (experiment)

For each test song: the 30 candidates the listening lists offer, re-ranked by how their 30-second iTunes previews sound to AST, compared with the page's current top 10. Made by `scripts/test_sound_rerank.py`. **From deep in the pool**: suggestions the page wouldn't show now (below its top 10).

## off-style (21 songs)

Previews: 21 of 21 test songs, 94% of candidates.

| List | genre overlap | share a genre | variety | from deep in the pool |
|---|---|---|---|---|
| listening | 9% | 34% | 90% | 0% |
| sound (raw) | 11% | 38% | 90% | 54% |
| blend (raw) | 10% | 35% | 90% | 28% |
| drop-unlike (raw) | 9% | 34% | 92% | 24% |
| sound (style) | 10% | 35% | 92% | 53% |
| blend (style) | 9% | 34% | 91% | 30% |
| drop-unlike (style) | 10% | 35% | 92% | 24% |

## typical (30 songs)

Previews: 30 of 30 test songs, 95% of candidates.

| List | genre overlap | share a genre | variety | from deep in the pool |
|---|---|---|---|---|
| listening | 61% | 97% | 87% | 0% |
| sound (raw) | 64% | 97% | 90% | 61% |
| blend (raw) | 63% | 97% | 92% | 29% |
| drop-unlike (raw) | 63% | 97% | 91% | 27% |
| sound (style) | 65% | 97% | 93% | 61% |
| blend (style) | 64% | 97% | 90% | 31% |
| drop-unlike (style) | 64% | 97% | 91% | 26% |

## Every song: off-style

### cardigan by Taylor Swift (indie folk (artist mostly pop))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Heather by Conan Gray | ✓ People Watching by Conan Gray |
| 2 | ✓ ceilings by Lizzy McAlpine | ✓ The A Team by Ed Sheeran |
| 3 | ✓ deja vu by Olivia Rodrigo | ✓ ceilings by Lizzy McAlpine |
| 4 | ✗ Levitating by Dua Lipa | ✓ Wicked Games by The Weeknd |
| 5 | ✓ drivers license by Olivia Rodrigo | ✓ drivers license by Olivia Rodrigo |
| 6 | ✓ Until I Found You by Stephen Sanchez | ✓ Heather by Conan Gray |
| 7 | ✓ Watermelon Sugar by Harry Styles | ✓ Liability by Lorde |
| 8 | ✗ Break My Heart by Dua Lipa | ✓ Before You Go by Lewis Capaldi |
| 9 | ✓ we fell in love in october by girl in red | ✓ Easy by Troye Sivan |
| 10 | ✓ Kyoto by Phoebe Bridgers | ✓ Lilith by Halsey |

### TEXAS HOLD 'EM by Beyoncé (country (artist mostly R&B))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Scared to Start by Michael Marcagi | ✓ Water by Tyla |
| 2 | ✓ Beautiful Things by Benson Boone | ✓ Lose Control by Teddy Swims |
| 3 | ✓ La noia by Angelina Mango | ✓ Belong Together by Mark Ambor |
| 4 | ✗ Home by Good Neighbours | ✓ Wicked Games by The Weeknd |
| 5 | ✓ Lose Control by Teddy Swims | ✓ Austin by Dasha |
| 6 | ✓ Austin by Dasha | ✗ Made for Me by Muni Long |
| 7 | ✓ Stick Season by Noah Kahan | ✓ La noia by Angelina Mango |
| 8 | ✓ Water by Tyla | ✓ greedy by Tate McRae |
| 9 | ✓ Tuta gold by Mahmood | ✓ Houdini by Dua Lipa |
| 10 | ✓ greedy by Tate McRae | ✓ Too Sweet by Hozier |

### BREAK MY SOUL by Beyoncé (house (artist mostly R&B))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ About Damn Time by Lizzo | ✓ Afraid to Feel by LF SYSTEM |
| 2 | ✗ Sunroof by Nicky Youre & dazy | ✗ Woman by Doja Cat |
| 3 | ✓ Afraid to Feel by LF SYSTEM | ✗ 2 Be Loved (Am I Ready) by Lizzo |
| 4 | ✗ APESHIT by THE CARTERS | ✗ Hold the Girl by Rina Sawayama |
| 5 | ✗ As It Was by Harry Styles | ✗ Sunroof by Nicky Youre & dazy |
| 6 | ✗ Surprise by Chlöe | ✗ What I Want by MUNA |
| 7 | ✗ 2 Be Loved (Am I Ready) by Lizzo | ✗ Surprise by Chlöe |
| 8 | ✗ Hold the Girl by Rina Sawayama | ✗ Pink Venom by BLACKPINK |
| 9 | ✗ DESPECHÁ by ROSALÍA | ✗ Treat Me by Chlöe |
| 10 | ✗ Treat Me by Chlöe | ✗ 2 Die 4 by Tove Lo |

### Everything in Its Right Place by Radiohead (electronic (artist mostly rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Where Is My Mind? by Pixies | ✗ In the Aeroplane Over the Sea by Neutral Milk Hotel |
| 2 | ✗ In the Aeroplane Over the Sea by Neutral Milk Hotel | ✗ There Is a Light That Never Goes Out by The Smiths |
| 3 | ✓ Black Swan by Thom Yorke | ✗ Do You Realize?? by The Flaming Lips |
| 4 | ✗ Only Shallow by My Bloody Valentine | ✓ The Eraser by Thom Yorke |
| 5 | ✗ When You Sleep by My Bloody Valentine | ✗ 1979 by The Smashing Pumpkins |
| 6 | ✓ Teardrop by Massive Attack | ✗ Rebellion (Lies) by Arcade Fire |
| 7 | ✗ Holland, 1945 by Neutral Milk Hotel | ✗ Float On by Modest Mouse |
| 8 | ✓ The Less I Know the Better by Tame Impala | ✗ Love Will Tear Us Apart by Joy Division |
| 9 | ✗ Obstacle 1 by Interpol | ✓ Glory Box by Portishead |
| 10 | ✓ The Eraser by Thom Yorke | ✗ Californication by Red Hot Chili Peppers |

### Heartless by Kanye West (synth-pop (artist mostly hip hop))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Reborn by KIDS SEE GHOSTS | ✓ Alright by Kendrick Lamar |
| 2 | ✓ 4th Dimension by KIDS SEE GHOSTS feat. Louis Prima | ✗ Praise the Lord (Da Shine) by A$AP Rocky feat. Skepta |
| 3 | ✗ family ties by Baby Keem & Kendrick Lamar | ✓ Hustlin’ by Rick Ross |
| 4 | ✓ goosebumps by Travis Scott feat. Kendrick Lamar | ✗ XO TOUR Llif3 by Lil Uzi Vert |
| 5 | ✗ XO TOUR Llif3 by Lil Uzi Vert | ✗ family ties by Baby Keem & Kendrick Lamar |
| 6 | ✓ HIGHEST IN THE ROOM by Travis Scott | ✓ Replay by Iyaz |
| 7 | ✗ No Role Modelz by J. Cole | ✓ Best I Ever Had by Drake |
| 8 | ✓ HUMBLE. by Kendrick Lamar | ✗ No Role Modelz by J. Cole |
| 9 | ✓ Mask Off by Future | ✓ Day ’n’ Nite (Nightmare) by Kid Cudi |
| 10 | ✓ Alright by Kendrick Lamar | ✓ HUMBLE. by Kendrick Lamar |

### Old Town Road by Lil Nas X (country rap (artist mostly pop and hip hop))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ bad guy by Billie Eilish | ✓ Ransom by Lil Tecca |
| 2 | ? Don't by eAeon feat. RM | ✓ Truth Hurts by Lizzo |
| 3 | ✗ Someone You Loved by Lewis Capaldi | ✓ Wow. by Post Malone |
| 4 | ✓ Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee | ✓ ROXANNE by Arizona Zervas |
| 5 | ✓ Lalala by Y2K & bbno$ | ✓ 7 rings by Ariana Grande |
| 6 | ✗ Don’t Call Me Up by Mabel | ✓ Talk by Khalid & Disclosure |
| 7 | ✓ moonchild by RM | ✓ I Like It by Cardi B, Bad Bunny & J Balvin |
| 8 | ✗ Piece of Your Heart by MEDUZA feat. Goodboys | ✓ moonchild by RM |
| 9 | ✓ seoul by RM | ✗ 3D by Jung Kook feat. Jack Harlow |
| 10 | ✗ Señorita by Shawn Mendes & Camila Cabello | ✓ Falling by Trevor Daniel |

### I Had Some Help by Post Malone (country (artist mostly hip hop and pop))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ A Bar Song (Tipsy) by Shaboozey | ✗ Belong Together by Mark Ambor |
| 2 | ✓ Austin (Boots Stop Workin’) by Dasha | ✓ Wind Up Missin’ You by Tucker Wetmore |
| 3 | ✗ Stargazing by Myles Smith | ✓ DEVIL YOU KNOW by Tyler Braden |
| 4 | ✗ Belong Together by Mark Ambor | ✓ Austin (Boots Stop Workin’) by Dasha |
| 5 | ✓ Beautiful Things by Benson Boone | ✓ Please Please Please by Sabrina Carpenter |
| 6 | ✗ MILLION DOLLAR BABY by Tommy Richman | ✗ Stargazing by Myles Smith |
| 7 | ✓ Wind Up Missin’ You by Tucker Wetmore | ✓ Pink Skies by Zach Bryan |
| 8 | ✓ DEVIL YOU KNOW by Tyler Braden | ✗ Good Luck, Babe! by Chappell Roan |
| 9 | ✓ Scared to Start by Michael Marcagi | ✗ Stick Season by Noah Kahan |
| 10 | ✓ Espresso by Sabrina Carpenter | ✓ A Bar Song (Tipsy) by Shaboozey |

### Get Lucky by Daft Punk (disco (artist mostly house))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Royals by Lorde | ✗ Rude by MAGIC! |
| 2 | ✗ Riptide by Vance Joy | ✗ Rather Be by Clean Bandit feat. Jess Glynne |
| 3 | ✓ Safe and Sound by Capital Cities | ✗ Lady (Hear Me Tonight) by Modjo |
| 4 | ✗ Rather Be by Clean Bandit feat. Jess Glynne | ✗ Shooting Stars by Bag Raiders |
| 5 | ✗ Rude by MAGIC! | ✗ Riptide by Vance Joy |
| 6 | ✗ Stolen Dance by Milky Chance | ✗ Stressed Out by twenty one pilots |
| 7 | ✗ Am I Wrong by Nico & Vinz | ✗ Blurred Lines by Robin Thicke |
| 8 | ✗ Can’t Hold Us by Macklemore & Ryan Lewis feat. Ray Dalton | ✗ Am I Wrong by Nico & Vinz |
| 9 | ✗ Lalala by Naughty Boy | ✗ Shut Up and Dance by WALK THE MOON |
| 10 | ✗ Stressed Out by twenty one pilots | ✗ Clarity by Zedd |

### Love on the Brain by Rihanna (soul (artist mostly pop and R&B))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Starving by Hailee Steinfeld & Grey feat. Zedd | ✓ Mercy by Shawn Mendes |
| 2 | ✗ Work From Home by Fifth Harmony feat. Ty Dolla $ign | ✗ Wicked Games by The Weeknd |
| 3 | ✗ Issues by Julia Michaels | ✗ Green Light by Lorde |
| 4 | ✗ PILLOWTALK by ZAYN | ✗ PILLOWTALK by ZAYN |
| 5 | ✓ Scars to Your Beautiful by Alessia Cara | ✗ Levitating by Dua Lipa |
| 6 | ✗ It Ain't Me by Kygo & Selena Gomez | ✓ Treat You Better by Shawn Mendes |
| 7 | ✓ Treat You Better by Shawn Mendes | ✗ Closer by The Chainsmokers ft. Halsey |
| 8 | ✗ Into You by Ariana Grande | ✓ Scars to Your Beautiful by Alessia Cara |
| 9 | ✗ Let Me Love You by DJ Snake feat. Justin Bieber | ✗ Heathens by twenty one pilots |
| 10 | ✗ Closer by The Chainsmokers ft. Halsey | ✗ Issues by Julia Michaels |

### Shallow by Lady Gaga (country ballad (artist mostly dance-pop))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Black Eyes by Bradley Cooper | ✗ Maybe It’s Time by Bradley Cooper |
| 2 | ✗ Maybe It’s Time by Bradley Cooper | ✓ Love Story by Taylor Swift |
| 3 | ✗ 7 rings by Ariana Grande | ✗ Wicked Games by The Weeknd |
| 4 | ✗ Levitating by Dua Lipa | ✗ Halo by Beyoncé |
| 5 | ✗ Royals by Lorde | ✓ Party in the USA by Miley Cyrus |
| 6 | ✗ Halo by Beyoncé | ✓ Teenage Dream by Katy Perry |
| 7 | ✗ Good Feeling by Flo Rida | ✗ Royals by Lorde |
| 8 | ✓ Teenage Dream by Katy Perry | ✗ Levitating by Dua Lipa |
| 9 | ✓ Party in the USA by Miley Cyrus | ✗ Black Eyes by Bradley Cooper |
| 10 | ✓ Love Story by Taylor Swift | ✗ 7 rings by Ariana Grande |

### Another One Bites the Dust by Queen (funk (artist mostly rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Eye of the Tiger by Survivor | ✗ Jessie’s Girl by Rick Springfield |
| 2 | ✗ Take On Me by a‐ha | ✗ Eye of the Tiger by Survivor |
| 3 | ✗ Don’t Stop Believin’ by Journey | ✗ Jump by Van Halen |
| 4 | ✗ Down Under by Men at Work | ✓ Wake Me Up Before You Go‐Go by Wham! |
| 5 | ✗ Jump by Van Halen | ✗ Hold the Line by Toto |
| 6 | ✗ Tainted Love by Soft Cell | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts |
| 7 | ✗ Your Love by The Outfield | ✗ Should I Stay or Should I Go by The Clash |
| 8 | ✗ Africa by Toto | ✗ Down Under by Men at Work |
| 9 | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts | ✗ Sultans of Swing by Dire Straits |
| 10 | ✗ Livin’ on a Prayer by Bon Jovi | ✗ Don’t You (Forget About Me) by Simple Minds |

### Heart of Glass by Blondie (disco (artist mostly new wave))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Echo Beach by Martha and the Muffins | ✗ Video Killed the Radio Star by The Buggles |
| 2 | ✗ Video Killed the Radio Star by The Buggles | ✗ Love Will Tear Us Apart by Joy Division |
| 3 | ✗ E=mc² by Big Audio Dynamite | ✗ Don’t You (Forget About Me) by Simple Minds |
| 4 | ✗ My Sharona by The Knack | ✓ Hot Stuff by Donna Summer |
| 5 | ✗ Love Shack by The B‐52s | ✗ Town Called Malice by The Jam |
| 6 | ✗ Cherry Bomb by The Runaways | ✗ Bette Davis Eyes by Kim Carnes |
| 7 | ✗ Don’t You Want Me by The Human League | ✗ Relax by Frankie Goes to Hollywood |
| 8 | ✗ Walk Like an Egyptian by The Bangles | ✗ Dear God by XTC |
| 9 | ✗ We Got the Beat by The Go‐Go’s | ✓ Stayin’ Alive by Bee Gees |
| 10 | ✗ Making Plans for Nigel by XTC | ✗ Walk Like an Egyptian by The Bangles |

### Miss You by The Rolling Stones (disco (artist mostly rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Stuck in the Middle With You by Stealers Wheel | ✗ Somebody to Love by Jefferson Airplane |
| 2 | ✗ More Than a Feeling by Boston | ✗ Proud Mary by Creedence Clearwater Revival |
| 3 | ✗ Long Train Runnin’ by The Doobie Brothers | ✗ White Room by Cream |
| 4 | ✗ Sunshine of Your Love by Cream | ✗ Sunshine of Your Love by Cream |
| 5 | ✗ The Boys Are Back in Town by Thin Lizzy | ✗ Losing My Religion by R.E.M. |
| 6 | ✗ A Horse With No Name by America | ✗ More Than a Feeling by Boston |
| 7 | ✗ My Sweet Lord by George Harrison | ✗ Fortunate Son by Creedence Clearwater Revival |
| 8 | ✗ Dreams by Fleetwood Mac | ✗ Sweet Home Alabama by Lynyrd Skynyrd |
| 9 | ✗ Sultans of Swing by Dire Straits | ✗ The Boys Are Back in Town by Thin Lizzy |
| 10 | ✗ La Grange by ZZ Top | ✗ Stairway to Heaven by Led Zeppelin |

### I Was Made for Lovin' You by KISS (disco (artist mostly hard rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Black Betty by Ram Jam | ✗ Highway to Hell by AC/DC |
| 2 | ✗ Poison by Alice Cooper | ✗ Poison by Alice Cooper |
| 3 | ✗ Eye of the Tiger by Survivor | ✗ My Sharona by The Knack |
| 4 | ✗ Jump by Van Halen | ✗ Paranoid by Black Sabbath |
| 5 | ✗ We’re Not Gonna Take It by Twisted Sister | ✗ Dream On by Aerosmith |
| 6 | ✗ The Final Countdown by Europe | ✗ Rock You Like a Hurricane by Scorpions |
| 7 | ✗ Hold the Line by Toto | ✗ More Than a Feeling by Boston |
| 8 | ✗ More Than a Feeling by Boston | ✗ Your Love by The Outfield |
| 9 | ✗ Your Love by The Outfield | ✗ The Boys Are Back in Town by Thin Lizzy |
| 10 | ✗ I Love Rock ’n’ Roll by Joan Jett & the Blackhearts | ✗ We’re Not Gonna Take It by Twisted Sister |

### Where Did You Sleep Last Night by Nirvana (folk blues (artist mostly grunge))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Black Hole Sun by Soundgarden | ✗ Karma Police by Radiohead |
| 2 | ✗ Black by Pearl Jam | ✗ Black by Pearl Jam |
| 3 | ✗ Would? by Alice in Chains | ✗ Californication by Red Hot Chili Peppers |
| 4 | ✗ Californication by Red Hot Chili Peppers | ✗ Nothing Else Matters by Metallica |
| 5 | ✗ 1979 by The Smashing Pumpkins | ✗ 1979 by The Smashing Pumpkins |
| 6 | ✗ Everlong by Foo Fighters | ✗ Everlong by Foo Fighters |
| 7 | ✗ Boulevard of Broken Dreams by Green Day | ✗ Would? by Alice in Chains |
| 8 | ✗ Karma Police by Radiohead | ✗ Black Hole Sun by Soundgarden |
| 9 | ✗ Nothing Else Matters by Metallica | ✗ Killing in the Name by Rage Against the Machine |
| 10 | ✗ Killing in the Name by Rage Against the Machine | ✗ Boulevard of Broken Dreams by Green Day |

### Landslide by Fleetwood Mac (folk (artist mostly soft rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Wild World by Yusuf | ✗ She’s Always a Woman by Billy Joel |
| 2 | ✓ A Horse With No Name by America | ✓ Vincent by Don McLean |
| 3 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ American Pie by Don McLean |
| 4 | ✓ Edge of Seventeen by Stevie Nicks | ✓ Your Song by Elton John |
| 5 | ✓ Ooh La La by Faces | ✗ Dust in the Wind by Kansas |
| 6 | ✗ Free Fallin’ by Tom Petty | ✓ Fire and Rain by James Taylor |
| 7 | ✓ Fire and Rain by James Taylor | ✓ My Sweet Lord by George Harrison |
| 8 | ✓ You’re So Vain by Carly Simon | ✓ Piano Man by Billy Joel |
| 9 | ✓ American Pie by Don McLean | ✗ Take It Easy by Eagles |
| 10 | ✗ Hotel California by Eagles | ✗ The Joker by Steve Miller Band |

### Going to California by Led Zeppelin (folk (artist mostly hard rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Wild World by Yusuf | ✗ Landslide by Fleetwood Mac |
| 2 | ✓ Ooh La La by Faces | ✗ Dust in the Wind by Kansas |
| 3 | ✓ Stuck in the Middle With You by Stealers Wheel | ✗ Behind Blue Eyes by The Who |
| 4 | ✗ Wish You Were Here by Pink Floyd | ✓ Pink Moon by Nick Drake |
| 5 | ✓ A Horse With No Name by America | ✓ Heart of Gold by Neil Young |
| 6 | ✓ For What It’s Worth by Buffalo Springfield | ✓ My Sweet Lord by George Harrison |
| 7 | ✓ My Sweet Lord by George Harrison | ✓ Ooh La La by Faces |
| 8 | ✗ Hotel California by Eagles | ✗ Take It Easy by Eagles |
| 9 | ✗ Paranoid by Black Sabbath | ✗ Wish You Were Here by Pink Floyd |
| 10 | ✓ Pink Moon by Nick Drake | ✓ A Horse With No Name by America |

### Midnight by Coldplay (electronic (artist mostly rock))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ? Blood Stutter by Handsome Ghost | ✓ Portal by Lights |
| 2 | ? All of the People by Panama Wedding | ✓ Medicine by The 1975 |
| 3 | ✓ Alone Again by Betty Who | ✗ Youth by Daughter |
| 4 | ✗ Say Something by A Great Big World | ✓ Breathe Me by Sia |
| 5 | ✗ Sweet Ophelia by Zella Day | ? Blood Stutter by Handsome Ghost |
| 6 | ✗ Come With Me Now by Kongos | ? Drowning by DWNTWN |
| 7 | ✗ Best Day of My Life by American Authors | ✓ Chandelier by Sia |
| 8 | ? Drowning by DWNTWN | ✗ Say Something by A Great Big World |
| 9 | ✓ Am I Wrong by Nico & Vinz | ✗ Photograph by Ed Sheeran |
| 10 | ✓ Riptide by Vance Joy | ✓ Am I Wrong by Nico & Vinz |

### I Can't Stop Loving You by Ray Charles (country (artist mostly soul))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ The Loco‐Motion by Little Eva | ✓ Can’t Help Falling in Love by Elvis Presley |
| 2 | ✗ Nothing Compares 2 U by Sinéad O’Connor | ✗ A Change Is Gonna Come by Sam Cooke |
| 3 | ✗ I Only Have Eyes for You by The Flamingos | ✗ The Great Pretender by The Platters |
| 4 | ✗ The Twist by Chubby Checker | ✗ Stand by Me by Ben E. King |
| 5 | ✗ Will You Love Me Tomorrow by The Shirelles | ✗ You Send Me by Sam Cooke |
| 6 | ✓ Crazy by Patsy Cline | ✗ Will You Love Me Tomorrow by The Shirelles |
| 7 | ✗ Runaround Sue by Dion | ✓ Crazy by Patsy Cline |
| 8 | ✗ When a Man Loves a Woman by Percy Sledge | ✓ I Fall to Pieces by Patsy Cline |
| 9 | ✓ Cathy’s Clown by The Everly Brothers | ✓ I’m Sorry by Brenda Lee |
| 10 | ✗ Stand by Me by Ben E. King | ✗ Up on the Roof by The Drifters |

### Stardust by Willie Nelson (jazz standard (artist mostly country))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Are You Sure Hank Done It This Way by Waylon Jennings | ✗ A Love That Will Never Grow Old by Emmylou Harris |
| 2 | ✗ Mama Tried by Merle Haggard and The Strangers | ✗ Me and Bobby McGee by Kris Kristofferson |
| 3 | ✗ Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson | ✗ Take Me Home, Country Roads by John Denver |
| 4 | ✗ Me and Bobby McGee by Kris Kristofferson | ✗ Hurt by Johnny Cash |
| 5 | ✗ A Love That Will Never Grow Old by Emmylou Harris | ✗ Mama Tried by Merle Haggard and The Strangers |
| 6 | ✗ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys | ✗ Jolene by Dolly Parton |
| 7 | ✗ Crazy by Patsy Cline | ✗ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys |
| 8 | ✗ Hurt by Johnny Cash | ✗ Crazy by Patsy Cline |
| 9 | ✗ Jolene by Dolly Parton | ✗ Are You Sure Hank Done It This Way by Waylon Jennings |
| 10 | ✗ Take Me Home, Country Roads by John Denver | ✗ Highwayman by Waylon Jennings, Willie Nelson, Johnny Cash & Kris Kristofferson |

### Lay Lady Lay by Bob Dylan (country (artist mostly folk))

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✗ Wild World by Yusuf | ✗ Catch the Wind by Donovan |
| 2 | ✗ The Sound of Silence by Simon & Garfunkel | ✗ America by Simon & Garfunkel |
| 3 | ✓ For What It’s Worth by Buffalo Springfield | ✗ I Feel the Earth Move by Carole King |
| 4 | ✗ Happy Together by The Turtles | ✗ It’s Too Late by Carole King |
| 5 | ✗ It’s Too Late by Carole King | ✗ California by Joni Mitchell |
| 6 | ✓ Turn! Turn! Turn! (To Everything There Is a Season) by The Byrds | ✗ Wild World by Cat Stevens |
| 7 | ✗ Helplessly Hoping by Crosby, Stills & Nash | ✗ Everybody’s Talkin’ (from Midnight Cowboy) by Harry Nilsson |
| 8 | ✗ Suzanne by Leonard Cohen | ✗ Helplessly Hoping by Crosby, Stills & Nash |
| 9 | ✓ The Night They Drove Old Dixie Down by The Band | ✗ Suzanne by Leonard Cohen |
| 10 | ✗ Everybody’s Talkin’ (from Midnight Cowboy) by Harry Nilsson | ✗ The Sound of Silence by Simon & Garfunkel |

## Every song: typical

### Jolene by Dolly Parton (country)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Take Me Home, Country Roads by John Denver | ✓ Dream a Little Dream of Me by Cass Elliot |
| 2 | ✓ The Gambler by Kenny Rogers | ✓ Annie’s Song by John Denver |
| 3 | ✓ Wild World by Yusuf | ✓ Take Me Home, Country Roads by John Denver |
| 4 | ✓ You’re So Vain by Carly Simon | ✓ The Gambler by Kenny Rogers |
| 5 | ✗ Ain’t No Sunshine by Bill Withers | ✓ Blue Bayou by Linda Ronstadt |
| 6 | ✓ The Devil Went Down to Georgia by The Charlie Daniels Band | ✓ Dust in the Wind by Kansas |
| 7 | ✓ Dream a Little Dream of Me by Cass Elliot | ✓ Fire and Rain by James Taylor |
| 8 | ✓ King of the Road by Roger Miller | ✓ My Sweet Lord by George Harrison |
| 9 | ✓ Son of a Preacher Man by Dusty Springfield | ✓ Everything I Own by Bread |
| 10 | ✓ Crazy by Patsy Cline | ✓ Forever and Ever, Amen by Randy Travis |

### Ring of Fire by Johnny Cash (country)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Highwayman by The Highwaymen | ✓ El Paso by Marty Robbins |
| 2 | ✓ Crazy by Patsy Cline | ✓ On The Road Again by Willie Nelson |
| 3 | ✓ King of the Road by Roger Miller | ✓ Big Iron by Marty Robbins |
| 4 | ✗ Louie Louie by The Kingsmen | ✓ Take Me Home, Country Roads by John Denver |
| 5 | ✓ In the Still of the Night by The Five Satins | ✓ I’m So Lonesome I Could Cry by Hank Williams with His Drifting Cowboys |
| 6 | ✓ Great Balls of Fire by Jerry Lee Lewis | ✓ Highwayman by The Highwaymen |
| 7 | ✓ Sixteen Tons by Tennessee Ernie Ford | ✓ Happy Together by The Turtles |
| 8 | ✓ Big Iron by Marty Robbins | ✓ The Gambler by Kenny Rogers |
| 9 | ✓ Take Me Home, Country Roads by John Denver | ✓ In the Still of the Night by The Five Satins |
| 10 | ✓ For What It’s Worth by Buffalo Springfield | ✓ Blue Suede Shoes by Carl Perkins |

### Slow Burn by Kacey Musgraves (country pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Light On by Maggie Rogers | ✓ July by Noah Cyrus |
| 2 | ✓ Nobody by Mitski | ✓ Garden Song by Phoebe Bridgers |
| 3 | ✓ The Bones by Maren Morris | ✓ Geyser by Mitski |
| 4 | ✓ So Hot You’re Hurting My Feelings by Caroline Polachek | ✓ I Could Use a Love Song by Maren Morris |
| 5 | ✓ Juice by Lizzo | ✓ Andromeda by Weyes Blood |
| 6 | ✓ MALAMENTE (Cap.1: Augurio) by ROSALÍA | ✓ cellophane by FKA twigs |
| 7 | ✓ Say It by Maggie Rogers | ✓ Nobody by Mitski |
| 8 | ✓ Andromeda by Weyes Blood | ✓ Tennessee Whiskey by Chris Stapleton |
| 9 | ✓ July by Noah Cyrus | ✓ Texas Sun by Khruangbin, Leon Bridges & Austin Jenkins |
| 10 | ✓ 7 rings by Ariana Grande | ✓ The Bones by Maren Morris |

### Karma Police by Radiohead (alternative rock)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Where Is My Mind? by Pixies | ✓ Losing My Religion by R.E.M. |
| 2 | ✓ Song 2 by Blur | ✓ Don’t Look Back in Anger by Oasis |
| 3 | ✓ Bitter Sweet Symphony by The Verve | ✓ Bitter Sweet Symphony by The Verve |
| 4 | ✓ Losing My Religion by R.E.M. | ✓ Scar Tissue by Red Hot Chili Peppers |
| 5 | ✓ 1979 by The Smashing Pumpkins | ✓ 1979 by The Smashing Pumpkins |
| 6 | ✓ Fade Into You by Mazzy Star | ✓ There Is a Light That Never Goes Out by The Smiths |
| 7 | ✓ Black Hole Sun by Soundgarden | ✓ Wonderwall by Oasis |
| 8 | ✓ Wonderwall by Oasis | ✓ Here Comes Your Man by Pixies |
| 9 | ✓ Everlong by Foo Fighters | ✓ Say It Ain’t So by Weezer |
| 10 | ✓ Loser by Beck | ✓ Fade Into You by Mazzy Star |

### Smells Like Teen Spirit by Nirvana (grunge)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Black Hole Sun by Soundgarden | ✓ Everlong by Foo Fighters |
| 2 | ✓ Killing in the Name by Rage Against the Machine | ✓ Would? by Alice in Chains |
| 3 | ✓ Song 2 by Blur | ✓ Man in the Box by Alice in Chains |
| 4 | ✓ Everlong by Foo Fighters | ✓ Even Flow by Pearl Jam |
| 5 | ✓ Seven Nation Army by The White Stripes | ✓ Song 2 by Blur |
| 6 | ✓ Wonderwall by Oasis | ✓ Basket Case by Green Day |
| 7 | ✓ Zombie by The Cranberries | ✓ Killing in the Name by Rage Against the Machine |
| 8 | ✓ No Rain by Blind Melon | ✓ Plush by Stone Temple Pilots |
| 9 | ✓ Enter Sandman by Metallica | ✓ Sweet Child o’ Mine by Guns N’ Roses |
| 10 | ✓ Basket Case by Green Day | ✓ Interstate Love Song by Stone Temple Pilots |

### Dreams by Fleetwood Mac (soft rock)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ Rocket Man (I Think It’s Going to Be a Long, Long Time) by Elton John |
| 2 | ✓ A Horse With No Name by America | ✓ Everybody Wants to Rule the World by Tears for Fears |
| 3 | ✓ Hotel California by Eagles | ✓ Hotel California by Eagles |
| 4 | ✓ Edge of Seventeen by Stevie Nicks | ✓ Free Fallin’ by Tom Petty |
| 5 | ✓ Baby Come Back by Player | ✓ Ventura Highway by America |
| 6 | ✓ Everybody Wants to Rule the World by Tears for Fears | ✓ Take It Easy by Eagles |
| 7 | ✓ Sultans of Swing by Dire Straits | ✓ Edge of Seventeen by Stevie Nicks |
| 8 | ✓ You’re So Vain by Carly Simon | ✓ The Joker by Steve Miller Band |
| 9 | ✓ My Sweet Lord by George Harrison | ✓ A Horse With No Name by America |
| 10 | ✓ Don’t Stop Believin’ by Journey | ✓ Take On Me by a‐ha |

### Wonderwall by Oasis (britpop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Bitter Sweet Symphony by The Verve | ✓ Creep by Radiohead |
| 2 | ✓ Song 2 by Blur | ✓ No Rain by Blind Melon |
| 3 | ✓ What’s My Age Again? by blink‐182 | ✓ Don’t Speak by No Doubt |
| 4 | ✓ What’s Up by 4 Non Blondes | ✓ Losing My Religion by R.E.M. |
| 5 | ✓ Losing My Religion by R.E.M. | ✓ Kiss Me by Sixpence None the Richer |
| 6 | ✓ No Rain by Blind Melon | ✓ Mr. Jones by Counting Crows |
| 7 | ✓ Two Princes by Spin Doctors | ✓ Save Tonight by Eagle‐Eye Cherry |
| 8 | ✓ Save Tonight by Eagle‐Eye Cherry | ✓ Torn by Natalie Imbruglia |
| 9 | ✓ Smells Like Teen Spirit by Nirvana | ✓ What’s Up by 4 Non Blondes |
| 10 | ✓ Zombie by The Cranberries | ✓ You Get What You Give by New Radicals |

### Master of Puppets by Metallica (thrash metal)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Symphony of Destruction by Megadeth | ✓ Raining Blood by Slayer |
| 2 | ✓ Cowboys From Hell by Pantera | ✓ Peace Sells by Megadeth |
| 3 | ✓ Raining Blood by Slayer | ✓ Painkiller by Judas Priest |
| 4 | ✓ Ace of Spades by Motörhead | ✓ Symphony of Destruction by Megadeth |
| 5 | ✓ Walk by Pantera | ✓ Cowboys From Hell by Pantera |
| 6 | ✓ Breaking the Law by Judas Priest | ✓ Smells Like Teen Spirit by Nirvana |
| 7 | ✓ Paranoid by Black Sabbath | ✓ Duality by Slipknot |
| 8 | ✓ The Trooper by Iron Maiden | ✓ Psychosocial by Slipknot |
| 9 | ✓ Holy Diver by Dio | ✓ Back in Black by AC/DC |
| 10 | ✓ The Number of the Beast by Iron Maiden | ✓ The Trooper by Iron Maiden |

### Blitzkrieg Bop by Ramones (punk)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Anarchy in the U.K. by Sex Pistols | ✓ Amoeba by Adolescents |
| 2 | ✓ Blank Generation by Richard Hell & the Voidoids | ✓ New Rose by The Damned |
| 3 | ✓ Sonic Reducer by Dead Boys | ✓ Anarchy in the U.K. by Sex Pistols |
| 4 | ✓ Amoeba by Adolescents | ✓ Ace of Spades by Motörhead |
| 5 | ✓ London Calling by The Clash | ✓ Alternative Ulster by Stiff Little Fingers |
| 6 | ✓ Cherry Bomb by The Runaways | ✓ Teenage Kicks by The Undertones |
| 7 | ✓ What’s My Age Again? by blink‐182 | ✓ God Save the Queen by Sex Pistols |
| 8 | ✓ Alternative Ulster by Stiff Little Fingers | ✓ Waiting Room by Fugazi |
| 9 | ✓ God Save the Queen by Sex Pistols | ✓ Neat Neat Neat by The Damned |
| 10 | ✓ Teenage Kicks by The Undertones | ✓ Cherry Bomb by The Runaways |

### Johnny B. Goode by Chuck Berry (rock and roll)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Great Balls of Fire by Jerry Lee Lewis | ✓ Good Golly Miss Molly by Little Richard |
| 2 | ✓ Summertime Blues by Eddie Cochran | ✓ La bamba by Ritchie Valens |
| 3 | ✓ Tutti Frutti by Little Richard | ✓ Rock Around the Clock by Bill Haley and His Comets |
| 4 | ✓ La bamba by Ritchie Valens | ✓ The Twist by Chubby Checker |
| 5 | ✓ Runaway by Del Shannon | ✓ Runaway by Del Shannon |
| 6 | ✓ Green Onions by Booker T. & the MG’s | ✓ That’ll Be the Day by Buddy Holly |
| 7 | ✓ Louie Louie by The Kingsmen | ✓ Tutti Frutti by Little Richard |
| 8 | ✓ C’mon Everybody by Eddie Cochran | ✓ Happy Together by The Turtles |
| 9 | ✓ Be‐Bop‐A‐Lula by Gene Vincent & His Blue Caps | ✓ Louie Louie by The Kingsmen |
| 10 | ✓ Good Golly Miss Molly by Little Richard | ✓ Jailhouse Rock by Elvis Presley |

### Billie Jean by Michael Jackson (pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Take On Me by a‐ha | ✓ Don’t You Want Me by The Human League |
| 2 | ✓ Maniac by Michael Sembello | ✓ Sweet Dreams (Are Made of This) by Eurythmics |
| 3 | ✓ Never Gonna Give You Up by Rick Astley | ✓ Tainted Love by Soft Cell |
| 4 | ✓ Africa by Toto | ✓ I Wanna Dance With Somebody (Who Loves Me) by Whitney Houston |
| 5 | ✓ Self Control by Laura Branigan | ✓ Self Control by Laura Branigan |
| 6 | ✓ Your Love by The Outfield | ✓ Down Under by Men at Work |
| 7 | ✓ Down Under by Men at Work | ✓ Stayin’ Alive by Bee Gees |
| 8 | ✓ Eye of the Tiger by Survivor | ✓ September by Earth, Wind & Fire |
| 9 | ✓ (I Just) Died in Your Arms by Cutting Crew | ✓ Never Gonna Give You Up by Rick Astley |
| 10 | ✓ Tainted Love by Soft Cell | ✓ Karma Chameleon by Culture Club |

### Blinding Lights by The Weeknd (synth-pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Dance Monkey by Tones and I | ✓ Levitating by Dua Lipa |
| 2 | ✓ Don’t Start Now by Dua Lipa | ✓ Adore You by Harry Styles |
| 3 | ✓ Roses (Imanbek remix) by SAINt JHN | ✓ Heat Waves by Glass Animals |
| 4 | ✓ Levitating by Dua Lipa | ✓ Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee |
| 5 | ✓ Falling by Trevor Daniel | ✓ Kings & Queens by Ava Max |
| 6 | ✓ ROXANNE by Arizona Zervas | ✓ Say So by Doja Cat |
| 7 | ✓ Watermelon Sugar by Harry Styles | ✓ Roses (Imanbek remix) by SAINt JHN |
| 8 | ✓ ily (i love you baby) by Surf Mesa feat. Emilee | ✓ Dance Monkey by Tones and I |
| 9 | ✓ Ride It by Regard | ✓ ily (i love you baby) by Surf Mesa feat. Emilee |
| 10 | ✓ death bed (coffee for your head) by Powfu feat. beabadoobee | ✓ Supalonely by BENEE feat. Gus Dapperton |

### Shake It Off by Taylor Swift (pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ All About That Bass by Meghan Trainor | ✓ Classic by MKTO |
| 2 | ✓ Rude by MAGIC! | ✓ Shower by Becky G |
| 3 | ✓ Cake by the Ocean by DNCE | ✓ Problem by Ariana Grande |
| 4 | ✓ Cool Kids by Echosmith | ✓ Habits (Stay High) by Tove Lo |
| 5 | ✓ Work From Home by Fifth Harmony feat. Ty Dolla $ign | ✓ Levitating by Dua Lipa |
| 6 | ✓ Classic by MKTO | ✓ Team by Lorde |
| 7 | ✓ Best Day of My Life by American Authors | ✓ Sweet but Psycho by Ava Max |
| 8 | ✓ Am I Wrong by Nico & Vinz | ✓ 7 rings by Ariana Grande |
| 9 | ✓ Budapest by George Ezra | ✓ Lips Are Movin by Meghan Trainor |
| 10 | ✓ Riptide by Vance Joy | ✓ Royals by Lorde |

### Fade Into You by Mazzy Star (dream pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Apocalypse by Cigarettes After Sex | ✓ New Slang by The Shins |
| 2 | ✓ Nothing’s Gonna Hurt You Baby by Cigarettes After Sex | ✓ Hallelujah by Jeff Buckley |
| 3 | ✓ Motion Sickness by Phoebe Bridgers | ✓ Karma Police by Radiohead |
| 4 | ✓ Alison by Slowdive | ✓ Pink Moon by Nick Drake |
| 5 | ✓ Duvet by bôa | ✓ Sweet Jane by Cowboy Junkies |
| 6 | ✓ The Night We Met by Lord Huron | ✓ Duvet by bôa |
| 7 | ✓ Cherry‐Coloured Funk by Cocteau Twins | ✓ Between the Bars by Elliott Smith |
| 8 | ✓ Here’s Where the Story Ends by The Sundays | ✓ In the Aeroplane Over the Sea by Neutral Milk Hotel |
| 9 | ✓ Where Is My Mind? by Pixies | ✓ Wicked Game by Chris Isaak |
| 10 | ✓ When the Sun Hits by Slowdive | ✓ Here’s Where the Story Ends by The Sundays |

### Teardrop by Massive Attack (trip hop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ In the Waiting Line by Zero 7 | ✓ Roads by Portishead |
| 2 | ✓ Glory Box by Portishead | ✓ Overcome by Tricky |
| 3 | ✓ Roads by Portishead | ✓ Hell Is Round the Corner by Tricky |
| 4 | ✓ Breathe by Télépopmusik | ✓ Kiara by Bonobo |
| 5 | ✓ The Sea by Morcheeba | ✓ 6 Underground by Sneaker Pimps |
| 6 | ✓ 6 Underground by Sneaker Pimps | ✓ Porcelain by Moby |
| 7 | ✓ Lebanese Blonde by Thievery Corporation | ✓ At the River by Groove Armada |
| 8 | ✓ Porcelain by Moby | ✓ Breathe by Télépopmusik |
| 9 | ✓ Hell Is Round the Corner by Tricky | ✓ Glory Box by Portishead |
| 10 | ✓ You Wish by Nightmares on Wax | ✓ La Femme d’argent by Air |

### One More Time by Daft Punk (house)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ D.A.N.C.E. by Justice | ✓ Safe and Sound by Capital Cities |
| 2 | ✓ Lady (Hear Me Tonight) by Modjo | ✓ Ghosts n Stuff by deadmau5 |
| 3 | ✓ Safe and Sound by Capital Cities | ✓ Lady (Hear Me Tonight) by Modjo |
| 4 | ✓ Move Your Feet by Junior Senior | ✓ DARE by Gorillaz featuring Shaun Ryder |
| 5 | ✓ Nightcall by Kavinsky & Lovefoxxx | ✓ Electric Feel by MGMT |
| 6 | ✗ Crazy by Gnarls Barkley | ✓ Hey Boy Hey Girl by The Chemical Brothers |
| 7 | ✓ Blinding Lights by The Weeknd | ✓ Walking on a Dream by Empire of the Sun |
| 8 | ✓ Walking on a Dream by Empire of the Sun | ✓ Paper Planes by M.I.A. |
| 9 | ✓ Genesis by Justice | ✓ Wake Me Up by Avicii |
| 10 | ✗ Hey Ya! by OutKast | ✓ Blinding Lights by The Weeknd |

### Windowlicker by Aphex Twin (idm)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ I Wanna Be Your STD by Jimmy Edgar | ✓ Foil by Autechre |
| 2 | ✓ LFO (Leeds Warehouse mix) by LFO | ✓ Time to Find Me (AFX fast mix) by Seefeel |
| 3 | ✓ Roygbiv by Boards of Canada | ✓ Brace Yourself Jason by μ‐Ziq |
| 4 | ✓ I Love Acid by Luke Vibert | ✓ Herzog by Clark |
| 5 | ✓ My Red Hot Car by Squarepusher | ✓ I Love Acid by Luke Vibert |
| 6 | ✓ Eyen by Plaid feat. Benet Walsh | ✓ Light Through the Veins by Jon Hopkins |
| 7 | ✓ Polygon Window by Polygon Window | ✓ I Wanna Be Your STD by Jimmy Edgar |
| 8 | ✓ Atlas by Battles | ✓ Polygon Window by Polygon Window |
| 9 | ✓ Dayvan Cowboy by Boards of Canada | ✓ A New Error by Moderat |
| 10 | ✓ Herzog by Clark | ✓ Gantz Graf by Autechre |

### Lose Yourself by Eminem (hip hop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Sunflower (Spider-Man: Into the Spider-Verse) by Post Malone & Swae Lee | ✓ HUMBLE. by Kendrick Lamar |
| 2 | ✓ Heathens by twenty one pilots | ✓ Fast Lane by Bad Meets Evil |
| 3 | ✓ Gangsta’s Paradise by Coolio featuring L.V. | ✓ Stronger by Kanye West |
| 4 | ✓ In da Club by 50 Cent | ✓ In da Club by 50 Cent |
| 5 | ✓ bad guy by Billie Eilish | ✓ X Gon’ Give It to Ya by DMX |
| 6 | ✓ Nothing Compares 2 U by Sinéad O’Connor | ✓ Ms. Jackson by OutKast |
| 7 | ✓ Hey Ya! by OutKast | ✓ Adrenaline Rush by Obie Trice |
| 8 | ✓ My Band by D12 | ✓ Ridin' by Chamillionaire |
| 9 | ✓ Remember the Name by Fort Minor feat. Styles of Beyond | ✓ Lighters by Bad Meets Evil featuring Bruno Mars |
| 10 | ✓ All the Small Things by blink‐182 | ✓ Hate It or Love It by The Game |

### Juicy by The Notorious B.I.G. (hip hop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ C.R.E.A.M. by Wu‐Tang Clan | ✓ It Was a Good Day by Ice Cube |
| 2 | ✓ It Was a Good Day by Ice Cube | ✓ Regulate by Warren G |
| 3 | ✓ Get Money by Junior M.A.F.I.A. | ✓ Boyz-N-The-Hood by Eazy‐E |
| 4 | ✓ Regulate by Warren G | ✓ I Got 5 on It by Luniz |
| 5 | ✓ Shook Ones Pt. II by Mobb Deep | ✓ Get Money by Junior M.A.F.I.A. |
| 6 | ✓ Ms. Fat Booty by Mos Def | ✓ Backseat Freestyle by Kendrick Lamar |
| 7 | ✓ I Got 5 on It by Luniz | ✓ Survival of the Fittest by Mobb Deep |
| 8 | ✓ Protect Ya Neck by Wu‐Tang Clan | ✓ Gangsta’s Paradise by Coolio featuring L.V. |
| 9 | ✓ No Diggity by Blackstreet | ✓ Ambitionz az a Ridah by 2Pac |
| 10 | ✓ Survival of the Fittest by Mobb Deep | ✓ Check Yo Self (remix) by Ice Cube |

### HUMBLE. by Kendrick Lamar (hip hop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ XO TOUR Llif3 by Lil Uzi Vert | ✓ Plain Jane by A$AP Ferg |
| 2 | ✓ iSpy by KYLE feat. Lil Yachty | ✓ T-Shirt by Migos |
| 3 | ✓ Mask Off by Future | ✓ Gucci Gang by Lil Pump |
| 4 | ? Like by Future 3 | ✓ King’s Dead by Jay Rock feat. Future |
| 5 | ✓ Congratulations by Post Malone feat. Quavo | ✓ Ric Flair Drip by Offset & Metro Boomin |
| 6 | ✓ King’s Dead by Jay Rock feat. Future | ✓ Look at Me! by XXXTENTACION |
| 7 | ✓ Panda by Desiigner | ✓ Panda by Desiigner |
| 8 | ✓ Gucci Gang by Lil Pump | ✓ XO TOUR Llif3 by Lil Uzi Vert |
| 9 | ✓ rockstar by Post Malone | ✓ rockstar by Post Malone |
| 10 | ✓ Strip That Down by Liam Payne feat. Quavo | ✓ Bodak Yellow by Cardi B |

### Superstition by Stevie Wonder (funk)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ September by Earth, Wind & Fire | ✓ Land of 1000 Dances by Wilson Pickett |
| 2 | ✓ Spirit in the Sky by Norman Greenbaum | ✓ Hold on I'm Comin' by Sam & Dave |
| 3 | ✓ Play That Funky Music by Wild Cherry | ✓ It’s Your Thing by The Isley Brothers |
| 4 | ✓ Stuck in the Middle With You by Stealers Wheel | ✓ Soul Man by Sam & Dave |
| 5 | ✓ (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson | ✓ September by Earth, Wind & Fire |
| 6 | ✓ I Want You Back by The Jackson 5 | ✓ Everyday People by Sly & the Family Stone |
| 7 | ✓ Respect by Aretha Franklin | ✓ I Heard It Through the Grapevine by Marvin Gaye |
| 8 | ✓ Green Onions by Booker T. & the MG’s | ✓ (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson |
| 9 | ✓ Love Train by The O’Jays | ✓ Play That Funky Music by Wild Cherry |
| 10 | ✓ My Girl by The Temptations | ✓ Love Train by The O’Jays |

### Respect by Aretha Franklin (soul)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Soul Man by Sam & Dave | ✓ Rescue Me by Fontella Bass |
| 2 | ✓ Sweet Soul Music by Arthur Conley | ✓ Son of a Preacher Man by Dusty Springfield |
| 3 | ✓ Walk Right In by The Rooftop Singers | ✓ Soul Man by Sam & Dave |
| 4 | ✓ Land of 1000 Dances by Wilson Pickett | ✓ Knock on Wood by Eddie Floyd |
| 5 | ✓ (I Don't Know Why) But I Do by Clarence “Frogman” Henry | ✓ Build Me Up Buttercup by The Foundations |
| 6 | ✓ Green Onions by Booker T. & the MG’s | ✓ Love Train by The O’Jays |
| 7 | ✓ (Your Love Keeps Lifting Me) Higher & Higher by Jackie Wilson | ✓ This Will Be (an Everlasting Love) by Natalie Cole |
| 8 | ✓ My Girl by The Temptations | ✗ Sugar, Sugar by The Archies |
| 9 | ✗ Sugar, Sugar by The Archies | ✓ Everyday People by Sly & the Family Stone |
| 10 | ✓ Stand by Me by Ben E. King | ✓ My Girl by The Temptations |

### What's Going On by Marvin Gaye (soul)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Smiling Faces Sometimes by The Undisputed Truth | ✓ Love Train by The O’Jays |
| 2 | ✓ What Becomes of the Broken Hearted by Jimmy Ruffin | ✓ My Girl by The Temptations |
| 3 | ✓ Let’s Stay Together by Al Green | ✓ Everyday People by Sly & the Family Stone |
| 4 | ✓ Respect by Aretha Franklin | ✓ The Tears of a Clown by Smokey Robinson & The Miracles |
| 5 | ✓ War by Edwin Starr | ✓ Superstition by Stevie Wonder |
| 6 | ✓ Ain’t No Sunshine by Bill Withers | ✓ Respect by Aretha Franklin |
| 7 | ✓ My Girl by The Temptations | ✓ Midnight Train to Georgia by Gladys Knight & the Pips |
| 8 | ✓ A Change Is Gonna Come by Sam Cooke | ✓ Ain’t Too Proud to Beg by The Temptations |
| 9 | ✓ Midnight Train to Georgia by Gladys Knight & the Pips | ✓ Smiling Faces Sometimes by The Undisputed Truth |
| 10 | ✓ People Get Ready by The Impressions | ✓ Lovely Day by Bill Withers |

### So What by Miles Davis (jazz)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ ’Round Midnight by Miles Davis Quintet | ✓ Moanin' by Art Blakey & The Jazz Messengers |
| 2 | ✓ Take Five by Dave Brubeck Quartet | ✓ Cantaloupe Island by Herbie Hancock |
| 3 | ✓ Goodbye Pork Pie Hat by Charles Mingus | ✓ Lonely Woman by Ornette Coleman |
| 4 | ✓ Moanin' by Art Blakey & The Jazz Messengers | ✓ Naima by John Coltrane |
| 5 | ✓ Take Five by Dave Brubeck | ✓ Monk’s Dream by Thelonious Monk Trio |
| 6 | ✓ Dedicated to You by Freddie Hubbard | ✓ My Foolish Heart by Bill Evans |
| 7 | ✓ Watermelon Man by Herbie Hancock | ✓ My Foolish Heart by Bill Evans Trio |
| 8 | ✓ Django by Grant Green | ✓ Dedicated to You by Freddie Hubbard |
| 9 | ✓ Monk’s Dream by Thelonious Monk Trio | ✓ When Sunny Gets Blue by McCoy Tyner |
| 10 | ✓ Stolen Moments by Oliver Nelson | ✓ Cheese Cake by Dexter Gordon |

### Take Five by Dave Brubeck Quartet (jazz)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Mo’ Better Blues by The Branford Marsalis Quartet featuring Terence Blanchard | ✓ Take Five by Dave Brubeck |
| 2 | ✓ Our Love Is Here to Stay by Marcus Roberts | ✓ Remember by Hank Mobley |
| 3 | ✓ It Never Entered My Mind by Mulgrew Miller & Wingspan | ✓ When It’s Sleepytime Down South by Wynton Marsalis |
| 4 | ✓ They Didn’t Believe Me by Beegie Adair | ✓ Take Ten by Paul Desmond |
| 5 | ✓ My Romance by Gene Ammons | ✓ Goodbye Pork Pie Hat by Charles Mingus |
| 6 | ✓ Goodbye Pork Pie Hat by Charles Mingus | ✓ I Guess I'll Hang My Tears Out To Dry (1999 Digital Remaster) by Dexter Gordon |
| 7 | ✓ I Got It Bad and That Ain’t Good by The Oscar Peterson Trio | ✓ Naima by John Coltrane |
| 8 | ✓ Moanin' by Art Blakey & The Jazz Messengers | ✓ God Bless the Child by Sonny Rollins |
| 9 | ✓ Tranquillity by Bobby Hutcherson | ✓ Moanin' by Art Blakey & The Jazz Messengers |
| 10 | ✓ When It’s Sleepytime Down South by Wynton Marsalis | ✓ Love for Sale by Cannonball Adderley |

### The Thrill Is Gone by B.B. King (blues)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Going Down by Freddie King | ✓ Born Under a Bad Sign by Albert King |
| 2 | ✓ Damn Right, I’ve Got the Blues by Buddy Guy | ✓ Dust My Broom by Elmore James |
| 3 | ✓ Dust My Broom by Elmore James | ✓ Spoonful by Howlin’ Wolf |
| 4 | ✓ Spoonful by Howlin’ Wolf | ✓ Damn Right, I’ve Got the Blues by Buddy Guy |
| 5 | ✓ Born Under a Bad Sign by Albert King | ✓ Boom Boom by John Lee Hooker |
| 6 | ✓ Boom Boom by John Lee Hooker | ✓ My Babe by Little Walter |
| 7 | ✓ My Babe by Little Walter | ✓ Going Down by Freddie King |
| 8 | ✓ Mannish Boy by Muddy Waters | ✓ Sweet Home Chicago by Robert Johnson |
| 9 | ✓ Sweet Home Chicago by Robert Johnson | ✓ Mannish Boy by Muddy Waters |
| 10 | ✓ Tears in Heaven by Eric Clapton | ✓ Tears in Heaven by Eric Clapton |

### Three Little Birds by Bob Marley & The Wailers (reggae)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Get Up, Stand Up by The Wailers | ✓ Police & Thieves by Junior Murvin |
| 2 | ✓ I Shot the Sheriff by The Wailers | ✓ Red Red Wine by UB40 |
| 3 | ✓ Riptide by Vance Joy | ✓ Legalize It by Peter Tosh |
| 4 | ✓ Legalize It by Peter Tosh | ✓ Night Nurse by Gregory Isaacs |
| 5 | ✓ Don’t Worry, Be Happy by Bobby McFerrin | ✓ I Shot the Sheriff by The Wailers |
| 6 | ✓ Pass the Dutchie by Musical Youth | ✓ Could You Be Loved? by Bob Marley |
| 7 | ✓ You Can Get It If You Really Want by Jimmy Cliff | ✓ 54-46 Was My Number by Toots & The Maytals |
| 8 | ✓ Night Nurse by Gregory Isaacs | ✓ Johnny B. Goode by Peter Tosh |
| 9 | ✓ The Harder They Come by Jimmy Cliff | ✓ The Harder They Come by Jimmy Cliff |
| 10 | ✓ The International Herb by Culture | ✓ One Draw by Rita Marley |

### Blowin' in the Wind by Bob Dylan (folk)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ For What It’s Worth by Buffalo Springfield | ✓ Vincent by Don McLean |
| 2 | ✓ Be My Baby by The Ronettes | ✓ I Walk the Line by Johnny Cash |
| 3 | ✗ People Get Ready by The Impressions | ✓ Teach Your Children by Crosby, Stills, Nash & Young |
| 4 | ✓ The Sound of Silence by Simon & Garfunkel | ✓ Suzanne by Leonard Cohen |
| 5 | ✗ A Change Is Gonna Come by Sam Cooke | ✓ My Sweet Lord by George Harrison |
| 6 | ✓ Imagine by John Lennon | ✓ Mrs. Robinson by Simon & Garfunkel |
| 7 | ✓ Johnny B. Goode by Chuck Berry | ✓ Heart of Gold by Neil Young |
| 8 | ✓ London Calling by The Clash | ✓ The Sound of Silence by Simon & Garfunkel |
| 9 | ✓ Sittin' On The Dock Of The Bay by Otis Redding | ✓ Mr. Tambourine Man by The Byrds |
| 10 | ✓ Fortunate Son by Creedence Clearwater Revival | ✗ People Get Ready by The Impressions |

### Fast Car by Tracy Chapman (folk pop)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Nothing Compares 2 U by Sinéad O’Connor | ✓ Wicked Game by Chris Isaak |
| 2 | ✓ Let Her Go by Passenger | ✓ Jolene by Dolly Parton |
| 3 | ✓ Free Fallin’ by Tom Petty | ✓ Landslide by Fleetwood Mac |
| 4 | ✓ Don’t Dream It’s Over by Crowded House | ✗ Stand by Me by Ben E. King |
| 5 | ✓ Down Under by Men at Work | ✓ Hotel California by Eagles |
| 6 | ✓ I’m Gonna Be (500 Miles) by The Proclaimers | ✓ Kiss Me by Sixpence None the Richer |
| 7 | ✓ Save Tonight by Eagle‐Eye Cherry | ✓ Let Her Go by Passenger |
| 8 | ✗ Stand by Me by Ben E. King | ✓ Brown Eyed Girl by Van Morrison |
| 9 | ✓ Take On Me by a‐ha | ✓ Free Fallin’ by Tom Petty |
| 10 | ✓ Time After Time by Cyndi Lauper | ✓ Losing My Religion by R.E.M. |

### Chan Chan by Buena Vista Social Club (son cubano)

| # | Now shown | Sound (style) |
|---|---|---|
| 1 | ✓ Mandinga by Rubén González | ✓ Petit pays by Cesária Évora |
| 2 | ✓ Amor verdadero by Afro-Cuban All Stars | ? Chan Chan by Compay Segundo, Eliades Ochoa y el Cuarteto Patria |
| 3 | ? Tuyo by Rodrigo Amarante | ✓ Chan Chan by Compay Segundo |
| 4 | ✓ ¿Dónde estabas tú? by Omara Portuondo | ✗ Fast Car by Tracy Chapman |
| 5 | ✓ Bamboleo by Gipsy Kings | ✗ Le vent nous portera by Noir Désir |
| 6 | ✓ Petit pays by Cesária Évora | ✓ Marieta by Ibrahim Ferrer |
| 7 | ✓ Bongo Bong by Manu Chao | ✓ Tamacun by Rodrigo y Gabriela |
| 8 | ✓ Me gustas tú by Manu Chao | ✗ A Horse With No Name by America |
| 9 | ✗ Le vent nous portera by Noir Désir | ✗ Golden Brown by The Stranglers |
| 10 | ✓ Bruca maniguá by Ibrahim Ferrer | ? Tuyo by Rodrigo Amarante |
