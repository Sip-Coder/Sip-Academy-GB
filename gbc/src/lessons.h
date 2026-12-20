/* Handheld walks adapted from docs/campus/products.js (field checks),
 * process-*.js (batches and tools) and encounters.js (academy crew).
 * Keep the guild and academy order from docs/campus/world.js. */
static const Lesson lessons[15] = {
    /* Source */
    {
        "Water", "Turbidity meter",
        "Inez filters the spring water. The meter reads how cloudy it is. A blue lamp glows at the UV station.",
        "The water looks clear. Which check can still find harmful microbes?",
        "A lab test for germs", "A clarity reading", "A bottle inspection",
        "Even crystal clear water can carry germs. Inez matches the lab results to the code on each batch."
    },
    {
        "Juice", "Citrus reamer",
        "Sol rolls each orange to spot bruises. The reamer squeezes the fruit. The juice gets a brief heat treatment, then a chill.",
        "The juice is pasteurized. Why send it to the shop in a cold van?",
        "To slow spoilage", "To keep pulp afloat", "To strain out seeds",
        "Heat reduces the number of microbes. Cold slows the growth of those left behind. A gentle turn lifts the settled pulp."
    },
    {
        "Milk", "Cream separator",
        "Mara checks a cold milk delivery. A spinning bowl splits the milk into skim milk and rich cream. Two pipes lead back to one tank.",
        "How can the dairy set the fat content of whole milk?",
        "Adjust the cream share", "Chill the milk longer", "Heat the milk longer",
        "Most of the fat goes with the cream. Blending a measured share back into skim milk gives each carton the same richness."
    },
    /* Cask */
    {
        "Wine", "Punchdown paddle",
        "Bubbles lift a raft of grape skins to the top of the vat. Alba sinks it with a paddle. A red swirl trails behind.",
        "Why does Alba keep pushing the skins back into the juice?",
        "Draw color and tannins", "Separate clear wine", "Remove grape seeds",
        "Wet skins release red pigments and tannins into the juice. Tannins give the wine a dry grip on your tongue."
    },
    {
        "Beer", "Brew kettle",
        "Aline drains a sweet liquid from the mashed malt. Hops tumble into the boiling kettle. The brew cools before the yeast goes in.",
        "What gives this golden ale most of its bitterness?",
        "Hops in the boil", "Malt in the mash", "Foam at the tap",
        "Heat changes acids in the hops into bitter compounds. The bitterness balances the sweetness of the malt."
    },
    {
        "Spirits", "Oak cask",
        "Clear drops leave the copper still and cooling coil. In the warehouse, Luca opens a cask of honey-colored malt whisky.",
        "When does this whisky pick up its toasted oak aroma?",
        "Resting in the cask", "Resting in the bottle", "Passing down the coil",
        "The spirit draws color and aroma from the oak as it rests. Ten more years in a glass bottle add no extra oak flavor."
    },
    /* Steep */
    {
        "Coffee", "Drum roaster",
        "Luz picks ripe red cherries. Their seeds are washed, dried and hulled. After roasting and cooling, the beans go into a bag.",
        "What escapes through the one-way valve on a fresh bag of coffee?",
        "Carbon dioxide", "Steam from washing", "Roasting oil",
        "Roasting makes carbon dioxide inside the beans. They release it for days. The valve lets gas escape and keeps air out."
    },
    {
        "Tea", "Leaf roller",
        "Asha picks pale green tips. The leaves wilt, then roll between plates. Their bruised edges turn coppery in the air.",
        "Why roll black tea leaves before letting them oxidize?",
        "Break open leaf cells", "Dry the leaves fully", "Sort leaves by size",
        "Broken cells let oxygen meet the leaf juices. Enzymes help the tea develop its color and flavor. Drying stops the change."
    },
    {
        "Kombucha", "Fermentation tank",
        "Ren cools sweet tea for the cellar. A living culture gives it a tang. Iona checks the batch before it goes into cold bottles.",
        "What does the fridge do to the live culture in this kombucha?",
        "Slows its activity", "Stops it for good", "Speeds it up",
        "The culture works more slowly in the cold. It can still make gas, so the crew checks for bulging bottles at delivery."
    },
    /* Energy */
    {
        "Health", "Citrus reamer",
        "Jin squeezes citrus and draws flavor from sliced ginger. Two blends reach the shop. One comes in a bottle twice as big.",
        "Which sugar figures let you compare the blends in equal glasses?",
        "Grams per 100 mL", "Grams per bottle", "Grams per case",
        "Use the same volume for both. A big bottle can hold more sugar in total even when each sip contains less."
    },
    {
        "Protein", "Pea mill",
        "Dara brings dry yellow peas to the mill. A fan lifts fine flour away from heavier grains. The fine powder goes into a shake.",
        "Which step separates protein-rich flour from starch?",
        "Air classification", "Homogenization", "Heat treatment",
        "Moving air carries the tiny protein-rich particles farther than the larger starch grains. Mixing comes later."
    },
    {
        "Energy", "Dosing pump",
        "Cam shows you a black guarana seed. It supplies caffeine. Noa matches the report to the extract before measuring a dose.",
        "Gus wants to check the caffeine in one serving. Which number helps?",
        "Milligrams of caffeine", "Calories per serving", "Grams of sugar",
        "Milligrams tell Gus how much caffeine is in his glass. Calories tell him how much food energy the drink supplies."
    },
    /* Culture */
    {
        "Carbonated", "Dissolved gas meter",
        "Alex checks the gas dissolved in cold lime soda. The filler keeps it under pressure. Now you hear a hiss as Nina lifts the cap.",
        "How should Nina pour to keep more fizz in the glass?",
        "Gently down the side", "High into the center", "In short hard bursts",
        "Tilt the glass and let the soda slide down the side. Less splashing means more carbon dioxide stays in the drink."
    },
    {
        "Fermented", "Apple press",
        "Lila pairs sweet apples with tart ones. The press yields sweet juice. Yeast gets to work and Joss tastes a dry, still cider.",
        "Why does the cider taste less sweet than the juice?",
        "Yeast used the sugars", "The press took them", "The filter caught them",
        "Yeast turns sugar into alcohol and carbon dioxide. Dry means little sweetness remains. Still means there is no fizz."
    },
    {
        "Regional", "Hibiscus kettle",
        "Marisol stirs a Mexican drink called agua de jamaica. Each dried red cup once held a seed pod. The water turns ruby red.",
        "Which part of the hibiscus gives this drink its color?",
        "The fleshy calyx", "The flower petals", "The seeds",
        "The calyx is the cup around the seed pod. Hot water draws out its red pigments. Marisol strains the drink and chills it."
    }
};
