if (window.location.pathname.includes("/my/quotes/create") ||
    window.location.pathname.includes("/my/quotes/reorder") ||
    window.location.pathname.includes("/my/quotes/duplicate")) {

    console.log('test new addons');
    var currentTab = 0;
    var currentMachine
    var currentProjectType

    showTab(currentTab);

    function showTab(n) {
        var x = document.getElementsByClassName("quotation-tab");
        x[n].style.display = "block";
        if (n == 0) {
            document.getElementById("prevBtn").style.display = "none";
        } else {
            document.getElementById("prevBtn").style.display = "inline";
        }
        if (n == (x.length - 1)) {
            overreview_create();
            document.getElementById("nextBtn").style.display = "none";
            document.getElementById("create-quotation").style.display = "inline";
        } else {
            document.getElementById("create-quotation").style.display = "none";
            document.getElementById("nextBtn").style.display = "inline";
        }
        if (n == (x.length - 2)) {
            resetVisability();
        }
        fixStepIndicator(n)
    }
    function nextPrev(n) {
        var x = document.getElementsByClassName("quotation-tab");
        x[currentTab].style.display = "none";
        currentTab = currentTab + n;
        showTab(currentTab);
    }

    function fixStepIndicator(n) {
        var i, x = document.getElementsByClassName("quotation-step");
        for (i = 0; i < x.length; i++) {
            x[i].className = x[i].className.replace("active", "");
        }
        x[n].className += " active";
    }
    function machine_change() {
        var element_machine_id = document.getElementById("machine_id")
        var machine_data = eval(element_machine_id.options[element_machine_id.selectedIndex].getAttribute("data"))
        var machine_data = machine_data && machine_data[0] || false;
        currentMachine = machine_data;
        console.log(currentMachine);
        var element_cylinder_line_id = document.getElementById("cylinder_line_id");

        const old_cylinder_lines = document.querySelectorAll("#machine_cylinder_line");
        if (old_cylinder_lines) {
            for (let old_cylinder_line of old_cylinder_lines) {
                old_cylinder_line.remove();
            }
        }

        var element_lpi_line_id = document.getElementById("lpi_line_id");

        const old_lpi_lines = document.querySelectorAll("#machine_lpi_line");
        if (old_lpi_lines) {
            for (let old_lpi_line of old_lpi_lines) {
                old_lpi_line.remove();
            }
        }

        var element_product_variant_line_id = document.getElementById("product_variant_line_id");

        const old_product_variant_lines = document.querySelectorAll("#machine_product_variant_line");
        if (old_product_variant_lines) {
            for (let old_product_variant_line of old_product_variant_lines) {
                old_product_variant_line.remove();
            }
        }

        var delivery_city = document.querySelector("input[name='delivery_city']:checked");
        if (delivery_city) {
            delivery_city.checked = false;
        }

        var print_side = document.querySelector("input[name='print_side']:checked");
        if (print_side) {
            print_side.checked = false;
        }


        var displacement_type = document.querySelector("input[name='displacement_type']:checked");
        if (displacement_type) {
            displacement_type.checked = false;
        }

        document.getElementById("displacement_value_id").selectedIndex = 0;
        document.getElementById("edge_bead_id").selectedIndex = 0;
        var project_type = thickness = notes = edge_bead_id = "";
        var print_width = color_count = distortion = margin_length = 0.00;

        if (machine_data) {
            var cylinder_lines = machine_data.cylinder_lines;
            for (let i = 0; i < cylinder_lines.length; i++) {
                const cylinder_line = cylinder_lines[i]
                var option = document.createElement("option");
                option.id = "machine_cylinder_line";
                option.text = cylinder_line.name;
                option.size = cylinder_line.size;
                option.value = cylinder_line.id;

                element_cylinder_line_id.appendChild(option);
            }

            var lpi_lines = machine_data.lpi_lines;
            for (let i = 0; i < lpi_lines.length; i++) {
                const lpi_line = lpi_lines[i]
                var option = document.createElement("option");
                option.id = "machine_lpi_line";
                option.text = lpi_line.name;
                option.value = lpi_line.id;

                if (i == 0) {
                    option.selected = true;
                }
                element_lpi_line_id.appendChild(option);
            }

            document.getElementById("lpi_value").value = machine_data.lpi_value

            var product_variant_lines = machine_data.product_variant_lines;
            for (let i = 0; i < product_variant_lines.length; i++) {
                const product_variant_line = product_variant_lines[i]
                var option = document.createElement("option");
                option.id = "machine_product_variant_line";
                option.text = product_variant_line.name;
                option.value = product_variant_line.id;

                if (i == 0) {
                    option.selected = true;
                }
                element_product_variant_line_id.appendChild(option);
            }

            project_type = machine_data.project_type
            currentProjectType = machine_data.project_type
            console.log('current project type is', currentProjectType);
            thickness = machine_data.thickness;
            print_width = machine_data.print_width;
            color_count = machine_data.color_count;
            distortion = machine_data.distortion;
            margin_length = machine_data.margin_length;
            notes = machine_data.notes
            edge_bead_id = machine_data.edge_bead_id

            if (machine_data.delivery_city) {
                document.querySelector(`input[name='delivery_city'][value=${machine_data.delivery_city}]`).checked = true
            }

            if (machine_data.print_side) {
                document.querySelector(`input[name='print_side'][value=${machine_data.print_side}]`).checked = true
            }

            if (machine_data.displacement_type) {
                document.querySelector(`input[name='displacement_type'][value=${machine_data.displacement_type}]`).checked = true
            }

            if (machine_data.displacement_value_id) {
                document.querySelector(`#displacement_value_id option[value='${machine_data.displacement_value_id}']`).selected = true
            }

            document.getElementById("microdot").checked = machine_data.microdot == "true" && true || false
            document.getElementById("logo").checked = machine_data.logo == "true" && true || false
            document.getElementById("cut_mask").checked = machine_data.cut_mask == "true" && true || false
            document.getElementById("cut_line").checked = machine_data.cut_line == "true" && true || false
            document.getElementById("separation").checked = machine_data.separation == "true" && true || false
            document.getElementById("cromalin").checked = machine_data.cromalin == "true" && true || false
            document.getElementById("prova").checked = machine_data.prova == "true" && true || false
            document.getElementById("silicon").checked = machine_data.silicon == "true" && true || false
            document.getElementById("acetate_height").value = machine_data.acetate_height
            document.getElementById("web_guide").checked = machine_data.web_guide == "true" && true || false

            if (machine_data.edge_bead_id) {
                document.querySelector(`#edge_bead_id option[value='${machine_data.edge_bead_id}']`).selected = true
            }
        }

        document.getElementById("project_type").innerHTML = project_type;
        document.getElementById("thickness").innerHTML = thickness;
        document.getElementById("machine_print_width").innerHTML = print_width;
        document.getElementById("machine_color_count").innerHTML = color_count;
        document.getElementById("distortion").innerHTML = distortion;
        document.getElementById("margin_length").innerHTML = margin_length;
        document.getElementById("machine_notes").innerHTML = notes;


        show_fields_project_type(project_type);
        for (let color of document.getElementById("tbody_colors").children) {
            compute_td_color_cm2(color.children);
        }

        for (let pantone_color of document.getElementById("tbody_pantone_colors").children) {
            compute_td_pantone_color_cm2(pantone_color.children);
        }

        displacement_type_change();
        compute_row_height();
        compute_full_print_width();
    }
    function show_fields_project_type(project_type) {
        var project_type = document.getElementById("project_type").innerHTML;
        if (project_type == "analog" || project_type == "montage") {
            document.getElementById("color_width").style = "";
            document.getElementById("color_height").style = "";
            document.getElementById("color_cm2").style = "";
            document.getElementById("pantone_color_width").style = "";
            document.getElementById("pantone_color_height").style = "";
            document.getElementById("pantone_color_cm2").style = "";

            for (let td_color_width_line of document.querySelectorAll("#td_color_width")) {
                td_color_width_line.style = "";
            }
            for (let td_color_height_line of document.querySelectorAll("#td_color_height")) {
                td_color_height_line.style = "";
            }
            for (let td_color_cm2_line of document.querySelectorAll("#td_color_cm2")) {
                td_color_cm2_line.style = "";
            }

            const td_pantone_color_width_lines = document.querySelectorAll("#td_pantone_color_width");
            if (td_pantone_color_width_lines) {
                for (let td_pantone_color_width_line of td_pantone_color_width_lines) {
                    td_pantone_color_width_line.style = "";
                }
            }
            const td_pantone_color_height_lines = document.querySelectorAll("#td_pantone_color_height");
            if (td_pantone_color_height_lines) {
                for (let td_pantone_color_height_line of td_pantone_color_height_lines) {
                    td_pantone_color_height_line.style = "";
                }
            }
            const td_pantone_color_cm2_lines = document.querySelectorAll("#td_pantone_color_cm2");
            if (td_pantone_color_cm2_lines) {
                for (let td_pantone_color_cm2_line of td_pantone_color_cm2_lines) {
                    td_pantone_color_cm2_line.style = "";
                }
            }

        } else {
            document.getElementById("color_width").style = "display:none;";
            document.getElementById("color_height").style = "display:none;";
            document.getElementById("color_cm2").style = "display:none;";
            document.getElementById("pantone_color_width").style = "display:none;";
            document.getElementById("pantone_color_height").style = "display:none;";
            document.getElementById("pantone_color_cm2").style = "display:none;";

            for (let td_color_width_line of document.querySelectorAll("#td_color_width")) {
                td_color_width_line.style = "display:none;";
            }
            for (let td_color_height_line of document.querySelectorAll("#td_color_height")) {
                td_color_height_line.style = "display:none;";
            }
            for (let td_color_cm2_line of document.querySelectorAll("#td_color_cm2")) {
                td_color_cm2_line.style = "display:none;";
            }

            const td_pantone_color_width_lines = document.querySelectorAll("#td_pantone_color_width");
            if (td_pantone_color_width_lines) {
                for (let td_pantone_color_width_line of td_pantone_color_width_lines) {
                    td_pantone_color_width_line.style = "display:none;";
                }
            }
            const td_pantone_color_height_lines = document.querySelectorAll("#td_pantone_color_height");
            if (td_pantone_color_height_lines) {
                for (let td_pantone_color_height_line of td_pantone_color_height_lines) {
                    td_pantone_color_height_line.style = "display:none;";
                }
            }
            const td_pantone_color_cm2_lines = document.querySelectorAll("#td_pantone_color_cm2");
            if (td_pantone_color_cm2_lines) {
                for (let td_pantone_color_cm2_line of td_pantone_color_cm2_lines) {
                    td_pantone_color_cm2_line.style = "display:none;";
                }
            }
        }

        if (project_type == "digital") {

            document.getElementById("lamination_material_kind_info").style = "";
            document.getElementById("displacement_info").style = "";
        } else {
            document.getElementById("print_material_size").value = "";

            document.getElementById("lamination_material_kind_info").style = "display:none;";

            var lamination_material_kind = document.querySelector("input[name='lamination_material_kind']:checked");
            if (lamination_material_kind) {
                lamination_material_kind.checked = false;
            }
            document.getElementById("displacement_info").style = "display:none;";
            var displacement_type = document.querySelector("input[name='displacement_type']:checked");
            if (displacement_type) {
                displacement_type.checked = false;
                displacement_type_change();
            }
        }

        if (project_type == "label" || project_type == "montage") {
            document.getElementById("print_side_info").style = "display:none;";

            var element_lpi_line_id = document.getElementById("lpi_line_id")
            element_lpi_line_id.style = "display:none;";
            element_lpi_line_id.selectedIndex = 0;

            document.getElementById("lpi_value").style = "";

        } else {
            document.getElementById("print_side_info").style = "";

            var element_lpi_value = document.getElementById("lpi_value")
            element_lpi_value.style = "display:none;";
            element_lpi_value.value = "";

            document.getElementById("lpi_line_id").style = "";
        }

        if (project_type == "analog" || project_type == "montage") {
            document.getElementById("print_material_kind_info").style = "display:none;";
            var print_material_kind = document.querySelector("input[name='print_material_kind']:checked");
            if (print_material_kind) {
                print_material_kind.checked = false;
            }

            document.getElementById("print_material_size_cylinder_info").style = "display:none;";
            document.getElementById("left_photocell_option_info").style = "display:none;";
            document.getElementById("left_photocell").checked = false;
            left_photocell_change();

            document.getElementById("right_photocell_option_info").style = "display:none;";
            document.getElementById("right_photocell").checked = false;
            right_photocell_change();


            document.getElementById("barcode_option_info").style = "display:none;";
            document.getElementById("barcode").checked = false;
            barcode_change();

            document.getElementById("line_width_row_height_info").style = "display:none;";
            document.getElementById("line_width").value = "";
            document.getElementById("cylinder_line_id").selectedIndex = 0;

            document.getElementById("line_cylinder_repeat_info").style = "display:none;";
            document.getElementById("line_repeat").value = "";
            compute_print_width();

            document.getElementById("cylinder_repeat").value = "";
            compute_row_height();

            document.getElementById("print_width_plate_height_info").style = "display:none;";

            document.getElementById("width_mm_info").style = "";
            document.getElementById("height_mm_info").style = "";
        } else {
            document.getElementById("print_material_kind_info").style = "";
            document.getElementById("print_material_size_cylinder_info").style = "";
            document.getElementById("left_photocell_option_info").style = "";
            document.getElementById("right_photocell_option_info").style = "";
            document.getElementById("barcode_option_info").style = "";
            document.getElementById("line_width_row_height_info").style = "";
            document.getElementById("line_cylinder_repeat_info").style = "";
            document.getElementById("print_width_plate_height_info").style = "";

            if (project_type == "digital") {
                document.getElementById("line_width_digital_info").style = "";
                document.getElementById("line_width_label_info").style = "display:none;";

                document.getElementById("row_height_digital_info").style = "";
                document.getElementById("row_height_label_info").style = "display:none;";
            } else {
                document.getElementById("line_width_digital_info").style = "display:none;";
                document.getElementById("line_width_label_info").style = "";

                document.getElementById("row_height_digital_info").style = "display:none;";
                document.getElementById("row_height_label_info").style = "";
            }

            document.getElementById("width_mm_info").style = "display:none;";
            document.getElementById("width_mm").value = "";

            document.getElementById("height_mm_info").style = "display:none;";
            document.getElementById("height_mm").value = "";
        }

        if (project_type == "montage") {
            document.getElementById("material_color_info").style = "";
            document.getElementById("length_mm_info").style = "";
            document.getElementById("prova_info").style = "";
            document.getElementById("silicon_info").style = "";
            document.getElementById("acetate_height_info").style = "";
            document.getElementById("separation_info").style = "";
            document.getElementById("cromalin_info").style = "";
            document.getElementById("edge_bead_info").style = "";
        } else {
            document.getElementById("material_color_info").style = "display:none;";


            var material_color = document.querySelector("input[name='material_color']:checked");
            if (material_color) {
                material_color.checked = false;
            }

            document.getElementById("length_mm_info").style = "display:none;";
            document.getElementById("length_mm").value = "";

            document.getElementById("prova_info").style = "display:none;";
            document.getElementById("silicon_info").style = "display:none;";
            document.getElementById("acetate_height_info").style = "display:none;";
            document.getElementById("separation_info").style = "display:none;";
            document.getElementById("cromalin_info").style = "display:none;";
            document.getElementById("edge_bead_info").style = "display:none;";
            document.getElementById("edge_bead_id").selectedIndex = 0;
        }

        if (project_type == "analog") {
            document.getElementById("no_copies_info").style = "";
            if (!document.getElementById("no_copies").value) {
                document.getElementById("no_copies").value = 1;
            }
        } else {
            document.getElementById("no_copies_info").style = "display:none;";
            document.getElementById("no_copies").value = "";
        }

        if (project_type == "label") {
            document.getElementById("label_width_height_info").style = "";
            document.getElementById("logo_info").style = "display:none;";
            document.getElementById("web_guide_info").style = "";
        } else {
            document.getElementById("label_width_height_info").style = "display:none;";
            document.getElementById("label_width").value = "";
            document.getElementById("label_height").value = "";
            document.getElementById("logo_info").style = "";
            document.getElementById("web_guide_info").style = "display:none;";
        }

    }
    function sub_customer_change() {
        if (document.getElementById("agent_partner").value) {
            var element_sub_customer_id = document.getElementById("sub_customer_id")
            var sub_customer_id = element_sub_customer_id.options[element_sub_customer_id.selectedIndex].value;

            var element_machine_id = document.getElementById("machine_id");
            for (let machine_option of element_machine_id.options) {
                if (machine_option.value && machine_option.getAttribute("partner_id") == sub_customer_id) {
                    machine_option.style = "";
                } else {
                    machine_option.style = "display:none;";
                }
            }

            var current_machine_option = element_machine_id.options[element_machine_id.selectedIndex];
            if (current_machine_option.value && current_machine_option.getAttribute("partner_id") != sub_customer_id) {
                current_machine_option.selected = false;
                machine_change();
            }
        }
    }

    function barcode_change() {
        if (document.getElementById("barcode").checked) {
            document.getElementById("barcode_info").style = "";
        } else {
            document.getElementById("barcode_info").style = "display:none;";
            document.getElementById("barcode_number").value = "";
        }
    }

    function left_photocell_change() {
        if (document.getElementById("left_photocell").checked) {
            document.getElementById("left_photocell_info").style = "";
        } else {
            document.getElementById("left_photocell_info").style = "display:none;";
        }
    }

    function right_photocell_change() {
        if (document.getElementById("right_photocell").checked) {
            document.getElementById("right_photocell_info").style = "";
        } else {
            document.getElementById("right_photocell_info").style = "display:none;";
        }
    }
    function color_count_change() {
        var color_count = document.querySelectorAll("#pantone_color_line").length;

        for (let color of document.getElementById("tbody_colors").children) {
            if (color.children[3].children[0].checked) {
                color_count += 1;
            }

            compute_td_color_cm2(color.children);
        }

        document.getElementById("color_count").innerHTML = color_count;
        compute_total_cm();
    }
    // ///////////////////////////////////////////////////////////////////

    // show the pantone table when pantone input checked
    function color_pantone_change() {
        if (document.getElementById("color_pantone").checked) {
            document.getElementById("pantone_colors_info").style = "";
        } else {
            document.getElementById("pantone_colors_info").style = "display:none;";

            for (let pantone_color_line of document.querySelectorAll("#pantone_color_line")) {
                pantone_color_line.remove();
            }
        }

        color_count_change();
    }

    function compute_color_cm2(ev) {
        compute_td_color_cm2(ev.parentElement.parentElement.children);
    }

    function compute_td_color_cm2(td_color) {
        if (td_color[3].children[0].checked) {
            var element_machine_id = document.getElementById("machine_id")
            var machine_data = eval(element_machine_id.options[element_machine_id.selectedIndex].getAttribute("data"))
            var machine_data = machine_data && machine_data[0] || false;
            var machine_margin_width = machine_data && machine_data.margin_width || 0;
            var machine_margin_length = machine_data && machine_data.margin_length || 0;

            var width_mm = parseFloat(td_color[4].children[0].value);
            var height_mm = parseFloat(td_color[5].children[0].value);

            if (isNaN(width_mm)) {
                width_mm = 0;
            }

            if (isNaN(height_mm)) {
                height_mm = 0;
            }

            if (width_mm != 0 & height_mm != 0) {
                td_color[6].innerHTML = (((width_mm + machine_margin_width) * (height_mm + machine_margin_length)) / 100).toFixed(2);
            } else {
                td_color[6].innerHTML = 0.0
            }
        } else {
            td_color[6].innerHTML = 0.0
        }

        compute_total_cm();
    }

    function compute_pantone_color_cm2(ev) {
        compute_td_pantone_color_cm2(ev.parentElement.parentElement.children);
    }

    function compute_td_pantone_color_cm2(td_pantone_color) {
        var element_machine_id = document.getElementById("machine_id")
        var machine_data = eval(element_machine_id.options[element_machine_id.selectedIndex].getAttribute("data"))
        var machine_data = machine_data && machine_data[0] || false;
        var machine_margin_width = machine_data && machine_data.margin_width || 0;
        var machine_margin_length = machine_data && machine_data.margin_length || 0;

        var width_mm = parseFloat(td_pantone_color[2].children[0].value);
        var height_mm = parseFloat(td_pantone_color[3].children[0].value);

        if (isNaN(width_mm)) {
            width_mm = 0;
        }

        if (isNaN(height_mm)) {
            height_mm = 0;
        }

        if (width_mm != 0 & height_mm != 0) {
            td_pantone_color[4].innerHTML = (((width_mm + machine_margin_width) * (height_mm + machine_margin_length)) / 100).toFixed(2);
        } else {
            td_pantone_color[4].innerHTML = 0.0
        }
        compute_total_cm();
    }

    // add a new line color when click the add like button
    let selectElementCounter = 0;
    function onclick_add_pantone_color() {
        var style_td = "display:none;";
        var tableBody = document.getElementById("tbody_pantone_colors");
        var project_type = document.getElementById("project_type").innerHTML;

        if (project_type == "analog" || project_type == "montage") {
            style_td = "";
        }

        const newRow = document.createElement("tr");
        newRow.setAttribute("id", "pantone_color_line")
        const selectElement = document.getElementById("pantone_color_select_element").cloneNode(true);

        const uniqueId = `pantone_color_select_element_${selectElementCounter}`;
        selectElement.setAttribute("id", uniqueId);
        selectElement.setAttribute("name", "color_id");
        selectElement.style.display = "block";
        selectElement.setAttribute("onchange", "updateColorCircle(this)");

        const td = document.createElement("td");
        td.appendChild(selectElement);

        newRow.innerHTML = `
            ${td.outerHTML}
            <td contenteditable="false"></td>
            <td id="td_pantone_color_width"  style=${style_td} contenteditable="false">
                <input type="number" step="0.01" id="pantone_color_width_mm" name="pantone_width_mm" onchange="compute_pantone_color_cm2(this)"></td>
            <td id="td_pantone_color_height" style=${style_td} contenteditable="false">
                <input type="number" step="0.01" id="pantone_color_height_mm" name="pantone_color_height_mm" onchange="compute_pantone_color_cm2(this)"></td>
            <td id="td_pantone_color_cm2" style=${style_td} contenteditable="false">0.00</td>
            <td><a class="remove-pantone-line" onclick="onclick_remove_pantone_color(this)"><i class="gg-trash"></i></a></td>
        `;

        tableBody.appendChild(newRow);
        selectElementCounter++;

        color_count_change();
        return false;
    }

    // updating the circle color
    function updateColorCircle(selectElement) {
        const selectedOption = selectElement.options[selectElement.selectedIndex];
        const row = selectElement.closest("tr");
        const tds = row.querySelectorAll("td");
        const colorHex = selectedOption.getAttribute("color");

        if (colorHex) {
            tds[1].innerHTML = `
                <div class="color-circle" style="background-color: ${colorHex};"></div>`;
        } else {
            tds[1].textContent = "";
        }
    }

    // remove color line when trash icon clicked
    function onclick_remove_pantone_color(pantone_color_line) {
        if (pantone_color_line.classList.contains("remove-pantone-line")) {
            pantone_color_line.parentElement.parentElement.remove();
        }

        color_count_change();
    }

    // ///////////////////////////////////////////////////////////////////

    function displacement_type_change() {
        var displacement_type = document.querySelector("input[name='displacement_type']:checked");
        displacement_type = displacement_type && displacement_type.value || "";

        if (displacement_type === "gradual" || displacement_type === "serial") {
            document.getElementById("displacement_value_label_info").style = "";
            document.getElementById("displacement_value_info").style = "";
        } else {
            document.getElementById("displacement_value_label_info").style = "display:none;";
            document.getElementById("displacement_value_info").style = "display:none;";
            document.getElementById("displacement_value_id").selectedIndex = 0;

        }

        compute_full_print_height();
    }

    var row_height;
    var plate_height;
    var cust_print_width;


    function compute_row_height() {
        var element_cylinder_line_id = document.getElementById("cylinder_line_id");
        var cylinder_size = element_cylinder_line_id.options[element_cylinder_line_id.selectedIndex].size;
        if (isNaN(cylinder_size)) {
            cylinder_size = 0;
        }

        var cylinder_repeat = parseFloat(document.getElementById("cylinder_repeat").value);
        if (isNaN(cylinder_repeat)) {
            cylinder_repeat = 0;
        }

        document.getElementById("row_height").innerHTML = cylinder_repeat && (cylinder_size / cylinder_repeat).toFixed(2) || 0
        row_height = cylinder_repeat && (cylinder_size / cylinder_repeat).toFixed(2) || 0
        console.log('row_height', row_height);
        compute_plate_height(cylinder_size)
    }

    function compute_plate_height(cylinder_size) {
        var distortion = parseFloat(document.getElementById("distortion").innerHTML);
        document.getElementById("plate_height").innerHTML = (cylinder_size - distortion).toFixed(2);
        plate_height = (cylinder_size - distortion).toFixed(2);
        console.log('plate_height', plate_height);
        compute_full_print_height();
    }

    function compute_print_width() {
        var line_width = parseFloat(document.getElementById("line_width").value);
        if (isNaN(line_width)) {
            line_width = 0;
        }

        var line_repeat = parseFloat(document.getElementById("line_repeat").value);
        if (isNaN(line_repeat)) {
            line_repeat = 0;
        }

        document.getElementById("print_width").innerHTML = (line_width * line_repeat).toFixed(2)
        cust_print_width = (line_width * line_repeat).toFixed(2);
        console.log('cust print', cust_print_width);
        compute_full_print_width();
        compute_full_print_height();
    }

    function compute_full_print_width() {
        var element_machine_id = document.getElementById("machine_id")
        var machine_data = eval(element_machine_id.options[element_machine_id.selectedIndex].getAttribute("data"))
        var machine_data = machine_data && machine_data[0] || false;
        var machine_margin_width = machine_data && machine_data.margin_width || 0;

        var print_width = parseFloat(document.getElementById("print_width").innerHTML);
        if (isNaN(print_width)) {
            print_width = 0;
        }

        document.getElementById("full_print_width").innerHTML = (print_width + machine_margin_width).toFixed(2)
        compute_total_cm();
    }

    function compute_full_print_height() {
        var displacement_type = document.querySelector("input[name='displacement_type']:checked");
        displacement_type = displacement_type && displacement_type.value || "";

        var plate_height = parseFloat(document.getElementById("plate_height").innerHTML);
        var margin_length = parseFloat(document.getElementById("margin_length").innerHTML);
        var full_print_height = plate_height + margin_length;

        if (displacement_type) {
            var element_displacement_value_id = document.getElementById("displacement_value_id");
            var displacement_value = parseFloat(element_displacement_value_id.options[element_displacement_value_id.selectedIndex].text);
            if (isNaN(displacement_value)) {
                displacement_value = 0;
            }

            if (displacement_type === "gradual") {
                full_print_height += displacement_value;
            } else if (displacement_type === "serial") {
                var line_repeat = parseFloat(document.getElementById("line_repeat").value);
                if (isNaN(line_repeat)) {
                    line_repeat = 0;
                }

                full_print_height += (displacement_value * (line_repeat - 1));
            }
        }

        document.getElementById("full_print_height").innerHTML = full_print_height.toFixed(2);
        compute_total_cm();
    }

    function compute_total_cm() {
        var project_type = document.getElementById("project_type").innerHTML;
        var total_cm = 0;
        if (project_type == "analog" || project_type == "montage") {
            for (let color of document.getElementById("tbody_colors").children) {
                if (color.children[3].children[0].checked) {
                    var color_cm2 = parseFloat(color.children[6].innerHTML);

                    if (isNaN(color_cm2)) {
                        color_cm2 = 0;
                    }

                    total_cm += color_cm2;

                }
            }

            for (let pantone_color of document.getElementById("tbody_pantone_colors").children) {
                var pantone_color_cm2 = parseFloat(pantone_color.children[4].innerHTML);

                if (isNaN(pantone_color_cm2)) {
                    pantone_color_cm2 = 0;
                }

                total_cm += pantone_color_cm2;
            }

            if (project_type == "analog") {
                var no_copies = parseFloat(document.getElementById("no_copies").value);
                if (isNaN(no_copies)) {
                    no_copies = 0;
                }

                total_cm *= no_copies;
            }

        } else {
            var full_print_width = parseFloat(document.getElementById("full_print_width").innerHTML);
            var full_print_height = parseFloat(document.getElementById("full_print_height").innerHTML);
            var color_count = parseFloat(document.getElementById("color_count").innerHTML);
            total_cm = (full_print_width * full_print_height * color_count) / 100;
        }



        document.getElementById("total_cm").innerHTML = total_cm.toFixed(2);
    }
    function prepare_copy_order_data(order_data) {
        var project_type = document.getElementById("project_type").innerHTML;
        document.getElementById("job_name").value = order_data.job_name;

        if (project_type == "digital" || project_type == "analog") {
            if (order_data.print_side) {
                document.querySelector(`input[name='print_side'][value=${order_data.print_side}]`).checked = true
            }

            if (order_data.lpi_line_id) {
                document.querySelector(`#lpi_line_id option[value='${order_data.lpi_line_id}']`).selected = true;
            }
        } else {
            document.getElementById("lpi_value").value = order_data.lpi_value;
        }

        if (project_type == "digital" || project_type == "label") {
            if (order_data.print_material_kind) {
                document.querySelector(`input[name='print_material_kind'][value=${order_data.print_material_kind}]`).checked = true
            }

            document.getElementById("left_photocell").checked = order_data.left_photocell == "true" && true || false
            left_photocell_change();
            if (order_data.left_photocell == "true") {
                if (order_data.left_photocell_mark) {
                    document.querySelector(`input[name='left_photocell_mark'][value=${order_data.left_photocell_mark}]`).checked = true
                }
                if (order_data.left_photocell_path) {
                    document.querySelector(`input[name='left_photocell_path'][value=${order_data.left_photocell_path}]`).checked = true
                }
            }

            document.getElementById("right_photocell").checked = order_data.right_photocell == "true" && true || false
            right_photocell_change();
            if (order_data.right_photocell == "true") {
                if (order_data.right_photocell_mark) {
                    document.querySelector(`input[name='right_photocell_mark'][value=${order_data.right_photocell_mark}]`).checked = true
                }
                if (order_data.right_photocell_path) {
                    document.querySelector(`input[name='right_photocell_path'][value=${order_data.right_photocell_path}]`).checked = true
                }
            }

            document.getElementById("barcode").checked = order_data.barcode == "true" && true || false
            barcode_change();
            if (order_data.barcode == "true") {
                document.getElementById("barcode_number").value = order_data.barcode_number;
            }

            document.getElementById("print_material_size").value = order_data.print_material_size;

            if (order_data.cylinder_line_id) {
                document.querySelector(`#cylinder_line_id option[value='${order_data.cylinder_line_id}']`).selected = true
            }

            document.getElementById("line_width").value = order_data.line_width;
            document.getElementById("line_repeat").value = order_data.line_repeat;
            compute_print_width();

            document.getElementById("cylinder_repeat").value = order_data.cylinder_repeat;
            compute_row_height();

            document.getElementById("cylinder_repeat").value = order_data.cylinder_repeat;
        }

        if (project_type == "analog" || project_type == "montage") {
            document.getElementById("width_mm").value = order_data.width_mm;
            document.getElementById("height_mm").value = order_data.height_mm;
        }

        if (project_type == "digital") {
            if (order_data.lamination_material_kind) {
                document.querySelector(`input[name='lamination_material_kind'][value=${order_data.lamination_material_kind}]`).checked = true
            }

            if (order_data.displacement_type) {
                document.querySelector(`input[name='displacement_type'][value=${order_data.displacement_type}]`).checked = true
                displacement_type_change();

                if (order_data.displacement_type === "gradual" || order_data.displacement_type === "serial") {
                    if (order_data.displacement_value_id) {
                        document.querySelector(`#displacement_value_id option[value='${order_data.displacement_value_id}']`).selected = true;
                        compute_full_print_height();
                    }
                }
            }
        }

        if (project_type == "montage") {
            if (order_data.material_color) {
                document.querySelector(`input[name='material_color'][value=${order_data.material_color}]`).checked = true;
            }

            document.getElementById("length_mm").value = order_data.length_mm;
            document.getElementById("prova").checked = order_data.prova == "true" && true || false;
            document.getElementById("silicon").checked = order_data.silicon == "true" && true || false;
            document.getElementById("acetate_height").value = order_data.acetate_height;
            document.getElementById("separation").checked = order_data.separation == "true" && true || false;
            document.getElementById("cromalin").checked = order_data.cromalin == "true" && true || false;

            if (order_data.edge_bead_id) {
                document.querySelector(`#edge_bead_id option[value='${order_data.edge_bead_id}']`).selected = true;
            }
        }

        if (project_type == "analog") {
            document.getElementById("no_copies").value = order_data.no_copies;
        }

        if (project_type == "label") {
            document.getElementById("label_width").value = order_data.label_width;
            document.getElementById("label_height").value = order_data.label_height;
            document.getElementById("web_guide").checked = order_data.web_guide == "true" && true || false
        } else {
            document.getElementById("logo").checked = order_data.logo == "true" && true || false
        }

        if (order_data.product_variant_line_id) {
            document.querySelector(`#product_variant_line_id option[value='${order_data.product_variant_line_id}']`).selected = true;
        }


        for (color_line of order_data.color_line_ids) {
            var tr_color = document.getElementById(`color_${color_line.color_id}`);
            tr_color.children[3].children[0].checked = true;
            if (project_type == "analog" || project_type == "montage") {
                tr_color.children[4].children[0].value = color_line.width_mm;
                tr_color.children[5].children[0].value = color_line.height_mm;

                compute_td_color_cm2(tr_color.children);
            }
        }
        document.getElementById("color_pantone").checked = order_data.color_pantone == "true" && true || false
        color_pantone_change();
        for (pantone_line of order_data.pantone_line_ids) {
            onclick_add_pantone_color();
            var tr_pantone_colors = document.getElementById("tbody_pantone_colors").children;
            var current_pantone_color = tr_pantone_colors[tr_pantone_colors.length - 1];
            var select_pantone_color = current_pantone_color.children[0].children[0];
            select_pantone_color.querySelector(`option[value='${pantone_line.color_id}']`).selected = true
            updateColorCircle(select_pantone_color);

            if (project_type == "analog" || project_type == "montage") {
                current_pantone_color.children[2].children[0].value = pantone_line.width_mm;
                current_pantone_color.children[3].children[0].value = pantone_line.height_mm;

                compute_td_pantone_color_cm2(current_pantone_color.children);
            }
        }

        color_count_change();
    }

    var formData = new FormData();
    let dataObj;
    function convertFormDataToObject(data) {
        let object = {};
        for (let [key, value] of data.entries()) {
            object[key] = value;
        }
        return object;
    }
    function collect_form_data() {
        var project_type = document.getElementById("project_type").innerHTML;
        // form data
        formData.append("partner_id", document.getElementById("partner_id").value);
        formData.append("reorder_of", document.getElementById("reorder_of").value);

        var element = document.getElementById("sub_customer_id");
        formData.append("sub_customer_id", element && element.options[element.selectedIndex].value || "");


        // attachments
        var quotation_attachments = document.getElementById("quotation_attachments").files
        for (let i = 0; i < quotation_attachments.length; i++) {
            formData.append("attachment", quotation_attachments[i])
        }

        formData.append("attachment_link", document.getElementById("attachment_link").value);

        // item
        var element = document.getElementById("machine_id");
        formData.append("machine_id", element.options[element.selectedIndex].value);

        var element = document.getElementById("cylinder_line_id");
        formData.append("cylinder_line_id", element.options[element.selectedIndex].value);

        var element = document.getElementById("lpi_line_id");
        formData.append("lpi_line_id", element.options[element.selectedIndex].value);
        formData.append("lpi_value", document.getElementById("lpi_value").value);

        var element = document.getElementById("product_variant_line_id");
        formData.append("product_variant_line_id", element.options[element.selectedIndex].value);

        var element = document.getElementById("displacement_value_id");
        formData.append("displacement_value_id", element.options[element.selectedIndex].value);

        formData.append("job_name", document.getElementById("job_name").value);

        var print_side = document.querySelector("input[name='print_side']:checked");
        formData.append("print_side", print_side && print_side.value || "");

        var print_material_kind = document.querySelector("input[name='print_material_kind']:checked");
        formData.append("print_material_kind", print_material_kind && print_material_kind.value || "");
        formData.append("print_material_size", document.getElementById("print_material_size").value);

        var lamination_material_kind = document.querySelector("input[name='lamination_material_kind']:checked");
        formData.append("lamination_material_kind", lamination_material_kind && lamination_material_kind.value || "");

        formData.append("barcode", document.getElementById("barcode").checked);
        formData.append("barcode_number", document.getElementById("barcode_number").value);

        var material_color = document.querySelector("input[name='material_color']:checked");
        formData.append("material_color", material_color && material_color.value || "");

        formData.append("label_width", document.getElementById("label_width").value);
        formData.append("label_height", document.getElementById("label_height").value);
        formData.append("line_width", document.getElementById("line_width").value);
        formData.append("line_repeat", document.getElementById("line_repeat").value);
        formData.append("cylinder_repeat", document.getElementById("cylinder_repeat").value);
        formData.append("length_mm", document.getElementById("length_mm").value);
        formData.append("width_mm", document.getElementById("width_mm").value);
        formData.append("height_mm", document.getElementById("height_mm").value);

        var left_photocell_mark = document.querySelector("input[name='left_photocell_mark']:checked");
        var left_photocell_path = document.querySelector("input[name='left_photocell_path']:checked");
        formData.append("left_photocell", document.getElementById("left_photocell").checked);
        formData.append("left_photocell_mark", left_photocell_mark && left_photocell_mark.value || "");
        formData.append("left_photocell_path", left_photocell_path && left_photocell_path.value || "");

        var right_photocell_mark = document.querySelector("input[name='right_photocell_mark']:checked");
        var right_photocell_path = document.querySelector("input[name='right_photocell_path']:checked");
        formData.append("right_photocell", document.getElementById("right_photocell").checked);
        formData.append("right_photocell_mark", right_photocell_mark && right_photocell_mark.value || "");
        formData.append("right_photocell_path", right_photocell_path && right_photocell_path.value || "");

        var element = document.getElementById("edge_bead_id");
        formData.append("edge_bead_id", element.options[element.selectedIndex].value);

        var color_lines = [];
        for (let color of document.getElementById("tbody_colors").children) {
            var td_color = color.children;
            var width_mm = 0;
            var height_mm = 0;

            if (project_type == "analog" || project_type == "montage") {
                width_mm = parseFloat(td_color[4].children[0].value) || 0;
                height_mm = parseFloat(td_color[5].children[0].value) || 0;
            }

            color_lines.push({
                "color_id": td_color[0].innerHTML,
                "is_checked": String(td_color[3].children[0].checked),
                "width_mm": width_mm,
                "height_mm": height_mm
            })
        }

        formData.append("color_lines", JSON.stringify(color_lines));

        var color_pantone = document.getElementById("color_pantone").checked;
        formData.append("color_pantone", color_pantone);

        var pantone_lines = [];
        var custom_pantone_lines = [];
        for (let pantone_color_line of document.querySelectorAll("#pantone_color_line")) {
            var td_pantone_color = pantone_color_line.children;
            var color_element = td_pantone_color[0].children[0];
            var width_mm = 0;
            var height_mm = 0;

            if (project_type == "analog" || project_type == "montage") {
                width_mm = parseFloat(td_pantone_color[2].children[0].value) || 0;
                height_mm = parseFloat(td_pantone_color[3].children[0].value) || 0;
            }

            if (color_element.options[color_element.selectedIndex].hasAttribute("color")) {
                customColorValue = color_element.options[color_element.selectedIndex].getAttribute("color");
            }
            colorName = color_element.options[color_element.selectedIndex].textContent.trim();

            pantone_lines.push({
                "color_id": color_element.options[color_element.selectedIndex].value,
                "width_mm": width_mm,
                "height_mm": height_mm,
            });
            custom_pantone_lines.push({
                "color_id": color_element.options[color_element.selectedIndex].value,
                "width_mm": width_mm,
                "height_mm": height_mm,
                "hex": customColorValue,
                "color_name": colorName
            })
        }

        formData.append("pantone_lines", JSON.stringify(pantone_lines));
        formData.append("custom_pantone_lines", JSON.stringify(custom_pantone_lines));

        formData.append("no_copies", document.getElementById("no_copies").value);

        var delivery_city = document.querySelector("input[name='delivery_city']:checked");
        formData.append("delivery_city", delivery_city && delivery_city.value || "");

        var displacement_type = document.querySelector("input[name='displacement_type']:checked");
        formData.append("displacement_type", displacement_type && displacement_type.value || "");

        formData.append("microdot", document.getElementById("microdot").checked);
        formData.append("logo", document.getElementById("logo").checked);
        formData.append("cut_mask", document.getElementById("cut_mask").checked);
        formData.append("cut_line", document.getElementById("cut_line").checked);
        formData.append("separation", document.getElementById("separation").checked);
        formData.append("cromalin", document.getElementById("cromalin").checked);
        formData.append("prova", document.getElementById("prova").checked);
        formData.append("silicon", document.getElementById("silicon").checked);
        formData.append("acetate_height", document.getElementById("acetate_height").value);
        formData.append("web_guide", document.getElementById("web_guide").checked);

        formData.append("customer_notes", document.getElementById("customer_notes").value);
        dataObj = convertFormDataToObject(formData);
    }

    function resetVisability() {
        console.log('view is reset');
        const overReviewElements = document.querySelectorAll('#overReview .col-6');
        overReviewElements.forEach(element => {
            element.style.display = 'none';
        });
    }

    var colorArray = [];
    function overreview_create() {
        let colorHandler = document.querySelector('.color_handler')
        collect_form_data();
        compute_total_cm();
        const totalCmValue = total_cm.innerText;
        console.log('total cm', totalCmValue);
        color_count_change(colorHandler)
        var colorData = dataObj.color_lines
        var colorLines = JSON.parse(colorData);
        const pantoneLines = JSON.parse(dataObj.custom_pantone_lines);
        var colorLinesHTML = '';
        var colorArray = ['#00a5eb', '#e20075', '#f8f400', '#000000', '#ffffff'];
        colorLines.forEach(function (color_line) {
            var colorValue = colorArray[color_line.color_id - 1];
            var isChecked = color_line.is_checked === 'true';

            colorLinesHTML += `
                        <tr>
                            <td>
                                <span>${color_line.color_id}</span>
                            </td>
                            <td>
                                <span style="width: 100%; height: 25px; display: inline-block; border: 1px solid black; background: ${colorValue}"></span>
                            </td>
                            <td>
                                ${isChecked ? '<span class="fa fa-check-square" aria-hidden="true"></span>' : '<span class="fa fa-square-o" aria-hidden="true"></span>'}
                            </td>
                            ${currentProjectType === "analog" || currentProjectType === "montage" ?
                    `
                                <td>
                                    <span>  ${color_line.width_mm} </span>
                                </td>
                                <td>
                                    <span> ${color_line.height_mm} </span>
                                </td>
                                `
                    : ''
                }
                        </tr>
                    `;
        });
        const pantoneLineDiv = document.getElementById('overview_pantones')

        if (pantoneLines && pantoneLines.length > 0) {
            console.log(pantoneLineDiv);
            pantoneLineDiv.style.display = 'block';

            const pantoneMap = pantoneLines.map(pantone => `
                        <tr>
                            <td> ${pantone.color_name}  </td>
                            <td> 
                                <span style="background-color: ${pantone.hex}; height:15px; width:150px"
                                class="pantone_color d-block"></span>  
                            </td>
                            ${currentProjectType === 'montage' || currentProjectType === 'analog' ?
                    `
                                    <td> ${pantone.width_mm}  </td>
                                    <td> ${pantone.height_mm}  </td>
                                `
                    :
                    ''
                }
                        </tr>
                        `).join('')
            let pantonesTbody = document.getElementById('custom_pantone_tbody');
            pantonesTbody.innerHTML = '';
            pantonesTbody.innerHTML += pantoneMap;

        } else {
            pantoneLineDiv.style.display = 'none'
        }
        let colorsDiv = document.getElementById('custom_colors_tbody');
        colorsDiv.innerHTML = '';
        colorsDiv.innerHTML += colorLinesHTML;

        // show and hide color width and height depend on project type 
        if (currentProjectType === "label" || currentProjectType === "digital") {
            document.getElementById('width__mm').style.display = "none";
            document.getElementById('height__mm').style.display = "none";
            document.getElementById('pantone__width_mm').style.display = "none";
            document.getElementById('pantone__height_mm').style.display = "none";
        } else {
            document.getElementById('width__mm').style.display = "";
            document.getElementById('height__mm').style.display = "";
            document.getElementById('pantone__width_mm').style.display = "";
            document.getElementById('pantone__height_mm').style.display = "";
        }

        if (currentProjectType === "analog" || currentProjectType === "digital") {
            document.getElementById('print__side').style.display = "block";
        } else {
            document.getElementById('print__side').style.display = "none";
        }

        if (currentProjectType === "label" || currentProjectType === "analog" || currentProjectType === "montage" || currentProjectType === "digital") {
            document.getElementById('plate__kind').style.display = "block";
            document.getElementById('machine_thickness').style.display = "block";
            document.getElementById('machine__printwidth').style.display = "block";
            document.getElementById('machine_color__count').style.display = "block";
            document.getElementById('machine__distortion').style.display = "block";
            document.getElementById('machine__lpi').style.display = "block";
        }
        if (currentProjectType === "label") {
            // info part
            document.getElementById('print__material_kind').style.display = "block";
            document.getElementById('left__photocell').style.display = "block";
            document.getElementById('right__photocell').style.display = "block";
            document.getElementById('bare__code').style.display = "block";

            // diminssions 
            document.getElementById('print__material_size').style.display = "block";
            document.getElementById('dim__cylinder').style.display = "block";
            document.getElementById('line__repeat').style.display = "block";
            document.getElementById('cylinder__repeat').style.display = "block";
            document.getElementById('label__width').style.display = "block";
            document.getElementById('label__height').style.display = "block";
            document.getElementById('line__width').style.display = "block";
            document.getElementById('row__height').style.display = "block";
            document.getElementById('print__width').style.display = "block";
            document.getElementById('plate__height').style.display = "block";
            document.getElementById('total__cm').style.display = "block";

            // machine info 
            document.getElementById('web__guide').style.display = "block";
        }
        if (currentProjectType === "montage") {
            // info part
            document.getElementById('material__color').style.display = "block";

            // diminssions 
            document.getElementById('cust__length').style.display = "block";
            document.getElementById('cust__width').style.display = "block";
            document.getElementById('cust__height').style.display = "block";
            document.getElementById('total__cm').style.display = "block";

            // machine info 
            document.getElementById('machine__logo').style.display = "block";
            document.getElementById('machine__prova').style.display = "block";
            document.getElementById('machine__silicon').style.display = "block";
            document.getElementById('acitate__height').style.display = "block";
            document.getElementById('machine__separation').style.display = "block";
            document.getElementById('machine__cromalin').style.display = "block";
            document.getElementById('edge__bead').style.display = "block";
        }
        if (currentProjectType === "analog") {
            // info part
            document.getElementById('print__side').style.display = "block";

            // diminssions 
            document.getElementById('cust__width').style.display = "block";
            document.getElementById('cust__height').style.display = "block";
            document.getElementById('total__cm').style.display = "block";

            // machine info 
            document.getElementById('machine__logo').style.display = "block";
        }
        if (currentProjectType === "digital") {
            // info part
            document.getElementById('print__side').style.display = "block";
            document.getElementById('print__material_kind').style.display = "block";
            document.getElementById('lamination__material').style.display = "block";
            document.getElementById('left__photocell').style.display = "block";
            document.getElementById('right__photocell').style.display = "block";
            document.getElementById('bare__code').style.display = "block";

            // diminssions 
            document.getElementById('print__material_size').style.display = "block";
            document.getElementById('dim__cylinder').style.display = "block";
            document.getElementById('line__repeat').style.display = "block";
            document.getElementById('cylinder__repeat').style.display = "block";
            document.getElementById('line__width').style.display = "block";
            document.getElementById('row__height').style.display = "block";
            document.getElementById('print__width').style.display = "block";
            document.getElementById('plate__height').style.display = "block";
            document.getElementById('total__cm').style.display = "block";

            // machine info 
            document.getElementById('displacement__type').style.display = "block";
            document.getElementById('displacement__value').style.display = "block";
            document.getElementById('machine__logo').style.display = "block";
        }

        // set the Order Info Data 
        document.querySelector('#job_name span').textContent = dataObj.job_name ? dataObj.job_name : '';
        document.querySelector('#machine_name span').textContent = currentMachine.name ? currentMachine.name : '';

        // Set Infoo Data

        document.querySelector('#material__color span').textContent = dataObj.material_color && dataObj.material_color !== '' ? dataObj.material_color : '';
        document.querySelector('#print__side span').textContent = dataObj.print_side && dataObj.print_side !== '' ? dataObj.print_side : '';
        document.querySelector('#print__material_kind span').textContent = dataObj.print_material_kind && dataObj.print_material_kind !== '' ? dataObj.print_material_kind : '';
        document.querySelector('#lamination__material span').textContent = dataObj.lamination_material_kind && dataObj.lamination_material_kind !== '' ? dataObj.lamination_material_kind : '';
        document.querySelector('#lamination__material span').textContent = dataObj.lamination_material_kind && dataObj.lamination_material_kind !== '' ? dataObj.lamination_material_kind : '';

        if (dataObj.left_photocell === "true") {
            document.querySelector('#left__photocell span.fa-square-o').style.display = "none"
            document.querySelector('#left__photocell span.fa-check-square').style.display = "inline"
            document.querySelector('#left__photocell_mark').style.display = "block"
            document.querySelector('#left__photocell_path').style.display = "block"
            document.querySelector('#left__photocell_mark span').textContent = dataObj.left_photocell_mark && dataObj.left_photocell_mark !== '' ? dataObj.left_photocell_mark : '';
            document.querySelector('#left__photocell_path span').textContent = dataObj.left_photocell_path && dataObj.left_photocell_path !== '' ? dataObj.left_photocell_path : '';
        } else {
            document.querySelector('#left__photocell span.fa-square-o').style.display = "inline"
            document.querySelector('#left__photocell span.fa-check-square').style.display = "none"
            document.querySelector('#left__photocell_mark').style.display = "none"
            document.querySelector('#left__photocell_path').style.display = "none"
        }

        if (dataObj.right_photocell === "true") {
            document.querySelector('#right__photocell span.fa-square-o').style.display = "none"
            document.querySelector('#right__photocell span.fa-check-square').style.display = "inline"
            document.querySelector('#right__photocell_mark').style.display = "block"
            document.querySelector('#right__photocell_path').style.display = "block"
            document.querySelector('#right__photocell_mark span').textContent = dataObj.right_photocell_mark ? dataObj.right_photocell_mark : '';
            document.querySelector('#right__photocell_path span').textContent = dataObj.right_photocell_path ? dataObj.right_photocell_path : '';
        } else {
            document.querySelector('#right__photocell span.fa-square-o').style.display = "inline"
            document.querySelector('#right__photocell span.fa-check-square').style.display = "none"
            document.querySelector('#right__photocell_mark').style.display = "none"
            document.querySelector('#right__photocell_path').style.display = "none"
        }
        if (dataObj.barcode === "true") {
            document.querySelector('#bare__code span.fa-square-o').style.display = "none"
            document.querySelector('#bare__code span.fa-check-square').style.display = "inline"
            document.querySelector('#bare__code_number').style.display = "block"
            document.querySelector('#bare__code_number span').textContent = dataObj.barcode_number ? dataObj.barcode_number : '';
        } else {
            document.querySelector('#bare__code span.fa-square-o').style.display = "inline"
            document.querySelector('#bare__code span.fa-check-square').style.display = "none"
            document.querySelector('#bare__code_number').style.display = "none"
        }

        // set dimensions data 
        document.querySelector('#print__material_size span').textContent = dataObj.print_material_size ? dataObj.print_material_size : '';
        // get the cylinder value
        const selectElement = document.getElementById('cylinder_line_id');
        const matchingOption = selectElement.querySelector(`option[value="${dataObj.cylinder_line_id}"]`);
        document.querySelector('#dim__cylinder span').textContent = matchingOption ? matchingOption.textContent : '';

        document.querySelector('#line__repeat span').textContent = dataObj.line_repeat ? dataObj.line_repeat : '';
        document.querySelector('#cylinder__repeat span').textContent = dataObj.cylinder_repeat ? dataObj.cylinder_repeat : '';
        document.querySelector('#label__width span').textContent = dataObj.label_width ? dataObj.label_width : '';
        document.querySelector('#label__height span').textContent = dataObj.label_height ? dataObj.label_height : '';
        document.querySelector('#line__width span').textContent = dataObj.line_width ? dataObj.line_width : '';
        document.querySelector('#row__height span').textContent = row_height ? row_height : '';
        document.querySelector('#print__width span').textContent = cust_print_width ? cust_print_width : '';
        document.querySelector('#plate__height span').textContent = plate_height ? plate_height : '';
        document.querySelector('#cust__length span').textContent = dataObj.length_mm ? dataObj.length_mm : '';
        document.querySelector('#cust__width span').textContent = dataObj.width_mm ? dataObj.width_mm : '';
        document.querySelector('#cust__height span').textContent = dataObj.height_mm ? dataObj.height_mm : '';
        document.querySelector('#total__cm span').textContent = totalCmValue ? totalCmValue : '';


        // set machine data
        document.querySelector('#displacement__type span').textContent = dataObj.displacement_type ? dataObj.displacement_type : '';
        document.querySelector('#displacement__type span').textContent = dataObj.displacement_type ? dataObj.displacement_type : '';

        const displacementSelect = document.getElementById('displacement_value_id');
        const selectedDisplacement = displacementSelect.querySelector(`option[value="${dataObj.displacement_value_id}"]`);
        document.querySelector('#displacement__value span').textContent = selectedDisplacement ? selectedDisplacement.textContent : '';

        const plateKindSelect = document.getElementById('product_variant_line_id');
        const selectedKind = plateKindSelect.querySelector(`option[value="${dataObj.product_variant_line_id}"]`);
        document.querySelector('#plate__kind span').textContent = selectedKind ? selectedKind.textContent : '';

        document.querySelector('#machine_thickness span').textContent = currentMachine.thickness ? currentMachine.thickness : '';
        document.querySelector('#machine__printwidth span').textContent = currentMachine.print_width ? currentMachine.print_width : '';
        document.querySelector('#machine_color__count span').textContent = currentMachine.color_count ? currentMachine.color_count : '';
        document.querySelector('#machine__distortion span').textContent = currentMachine.distortion ? currentMachine.distortion : '';

        if (currentProjectType === "digital" || currentProjectType === "analog") {
            const lpiSelect = document.getElementById('lpi_line_id');
            const selectedLpi = lpiSelect.querySelector(`option[value="${dataObj.lpi_line_id}"]`);
            document.querySelector('#machine__lpi span').textContent = selectedLpi ? selectedLpi.textContent : '';
        } else {
            document.querySelector('#machine__lpi span').textContent = dataObj.lpi_value ? dataObj.lpi_value : '';
        }


        if (dataObj.web_guide === "true") {
            document.querySelector('#web__guide span.fa-square-o').style.display = "none"
            document.querySelector('#web__guide span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#web__guide span.fa-square-o').style.display = "inline"
            document.querySelector('#web__guide span.fa-check-square').style.display = "none"
        }

        if (dataObj.logo === "true") {
            document.querySelector('#machine__logo span.fa-square-o').style.display = "none"
            document.querySelector('#machine__logo span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#machine__logo span.fa-square-o').style.display = "inline"
            document.querySelector('#machine__logo span.fa-check-square').style.display = "none"
        }
        if (dataObj.prova === "true") {
            document.querySelector('#machine__prova span.fa-square-o').style.display = "none"
            document.querySelector('#machine__prova span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#machine__prova span.fa-square-o').style.display = "inline"
            document.querySelector('#machine__prova span.fa-check-square').style.display = "none"
        }
        if (dataObj.silicon === "true") {
            document.querySelector('#machine__silicon span.fa-square-o').style.display = "none"
            document.querySelector('#machine__silicon span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#machine__silicon span.fa-square-o').style.display = "inline"
            document.querySelector('#machine__silicon span.fa-check-square').style.display = "none"
        }

        document.querySelector('#acitate__height span').textContent = dataObj.acetate_height ? dataObj.acetate_height : '';


        if (dataObj.separation === "true") {
            document.querySelector('#machine__separation span.fa-square-o').style.display = "none"
            document.querySelector('#machine__separation span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#machine__separation span.fa-square-o').style.display = "inline"
            document.querySelector('#machine__separation span.fa-check-square').style.display = "none"
        }
        if (dataObj.cromalin === "true") {
            document.querySelector('#machine__cromalin span.fa-square-o').style.display = "none"
            document.querySelector('#machine__cromalin span.fa-check-square').style.display = "inline"
        } else {
            document.querySelector('#machine__cromalin span.fa-square-o').style.display = "inline"
            document.querySelector('#machine__cromalin span.fa-check-square').style.display = "none"
        }

        const edgeSelect = document.getElementById('edge_bead_id');
        const selectedEdge = edgeSelect.querySelector(`option[value="${dataObj.edge_bead_id}"]`);
        document.querySelector('#edge__bead span').textContent = selectedEdge ? selectedEdge.textContent : '';
    }


    function onclick_quotation_create() {
        collect_form_data();
        const path = "/my/quotes/new"
        fetch("/my/quotes/new", {
            method: "POST",
            body: formData
        }).then((response) => response.json()).then((result) => {
            if (Object.keys(result.errors).length !== 0) {
                var element = document.getElementById("s_website_form_result");
                element.innerHTML = '<p style="color:red;">' + result.errors + '</p>';
            }
            else {
                window.location.replace(window.location.origin + (result.task_url || "/my/quotes/create/success"));
            }
        });

    }

    function onclick_quotation_discard() {
        window.history.back();
    }

    if (document.readyState === "complete") {
        left_photocell_change();
        right_photocell_change();
        barcode_change();
        machine_change();
        sub_customer_change();
        color_pantone_change();
        compute_print_width();


        for (let color of document.getElementById("tbody_colors").children) {
            compute_td_color_cm2(color.children);
        }

        if (window.location.pathname.includes("/my/quotes/reorder") || window.location.pathname.includes("/my/quotes/duplicate")) {
            const copy_order_data = eval(document.getElementById("copy_order_data").value);
            const order_data = copy_order_data && copy_order_data[0] || false;
            if (order_data) {
                prepare_copy_order_data(order_data);
            }
        }
    }
}